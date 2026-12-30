"""Modules inside the rx2660: air baffle, fans on their boards, disks, backplanes, I/O assembly, power supply, DVD drive, cables.
Millimetres in the server's own frame. Sources and estimates: sources.md, "Inside"."""

import math

from machines.gateway import boards as gateway_boards
from machines.rx2660 import layout as lay
from machines.dc5800.units import bx, pic, slab
from machines.dl380g9.board import FACING_FRONT, FACING_REAR, FACING_RIGHT, Kit
from machines.rx2660.board import add
from machines.rx2660.kit import B, F, rect, sheet


def baffle(m, arts):
    """Plain black hood that fills the space between the processor cage and the cover. No photo shows it."""
    x0, x1, y0, y1, _, z1 = lay.CAGE
    k, lo, hi = Kit(arts), z1 + 1.8, 76.0  # the latch well of the cover reaches down to 77 mm
    bx(k, x0, x1, y0, y1, hi - 1.6, hi, "plastic")
    for x in (x0, x1 - 1.6, 4.2):
        bx(k, x, x + 1.6, y0, y1, lo, hi - 1.6, "plastic")
    bx(k, x0 + 1.6, x1 - 1.6, y0, y0 + 1.6, lo, hi - 1.6, "plastic")
    for x, _ in lay.CPUS:
        k.at(x, -20, hi).box(30, 12, 0.8, "plastic", taper=0.6)
    for x in (x0 + 9, x1 - 9):
        k.at(x, y1 - 9, hi).tube([(4, 0), (4, 0.6), (2, 0.6, "dark"), (0.3, 0.6)], "steel", "z", 14)
    return [k.make("bits_baffle", m["inside"])]


# --- fans ---------------------------------------------------------------------------------------------------


def fans(m, arts, places, name):
    """Hot-swap fans: black housing with the wheel to the front, a square recess with a maroon grip above. The two rows of cubes with
    square tops are HP's own drawing on the cover label; the rest is after fans of the sister server."""
    out = Kit(arts)
    z0 = lay.FZ + 0.2
    for x, y in places:
        k = Kit(arts, (x, y + 21, z0 + 29.6), FACING_REAR)
        k.at().fan(56.8, 40, 27.4, 13, 7, -1, -42, "fan")
        for a in range(4):
            t = math.tau * a / 4 + 0.5
            k.wire(
                [(12 * math.cos(t), 12 * math.sin(t), -1.2), (27 * math.cos(t), 27 * math.sin(t), -1.2)], 1.0, "fan", 4
            )
        w = Kit(arts, (x, y, z0))
        w.at().box(56.8, 41, 1.4, "fan", z=59.0)
        w.box(26, 26, 0.2, "dark", z=60.3)
        w.box(9, 22, 2.2, "maroon", z=60.4, taper=0.5)
        w.box(26, 4, 1.4, "maroon", y=9, z=60.4)
        add(out, k)
        add(out, w)
    return [out.make(name, m["inside"])]


def fan_board(m, arts, box, places, name, front=False):
    x0, y0, x1, y1 = box
    k = Kit(arts, (0, 0, lay.FZ - 0.2))
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if front:  # the corner over the display socket and the step at the left, as on the photo
        outline = [
            (x0 + 14, y0),
            (-66, y0),
            (-66, y0 - 18),
            (-18, y0 - 18),
            (-18, y0),
            (x1, y0),
            (x1, y1),
            (x0, y1),
            (x0, y0 + 24),
            (x0 + 14, y0 + 24),
        ]
        box = (x0, y0 - 18, x1, y1)
    gateway_boards.sheet(k, name, outline, box, "edge")
    for x, y in places:  # one socket in front of each fan
        k.at(x + 20, y - 24.4, 0).box(8, 4, 7, "black", z=0.1)
    if front:
        for a, b in ((-150, -96), (-88, -30)):
            bx(k, a, b, y1 - 7, y1 - 1, 0.1, 9, "black")
        k.at(x1 - 16, y1 - 6, 0).box(18, 9, 11, "white", z=0.1, taper=0.3)
        bx(k, -58, -26, F + 21, F + 38, -9.4, -1.7, "vgablue")
    else:
        for a in (118, 176):
            bx(k, a, a + 34, y1 - 5.6, y1 - 1, 0.1, 7, "black")
    return [k.make("bits_" + name, m["inside"])]


# --- disks ----------------------------------------------------------------------------------------------------


def disk(m, arts, i):
    """2.5 inch SAS disk on edge behind the closed model's carrier front."""
    x = lay.BP_X[i]
    k = Kit(arts)
    x0, x1, y0, y1, z0, z1 = x - 6.6, x + 7.6, F + 27, lay.DISK_END, 7.0, 77.0
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, "disk", floor=True)
    pic(k, "disk72", (x1 + 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0, 1, 0), (0, 0, 1), y1 - y0 - 1, 69)
    pic(k, "diskpcb", (x0 - 0.05, (y0 + y1) / 2, (z0 + z1) / 2), (0, -1, 0), (0, 0, 1), y1 - y0 - 1, 69)
    for z in (z0 - 1.8, z1):  # rails, with the row of bright springs behind the front
        bx(k, x0 + 0.6, x1 - 0.6, F + 14, y1 + 5, z, z + 1.8, "black")
    for j in range(9):
        z = 9 + 7.8 * j
        bx(k, x0 + 0.4, x1 - 0.4, F + 14, F + 26, z, z + 3.2, "alu")
    return [k.make("bits_disk", m["inside"])]


def blanks(m, arts):
    """Hollow plastic bodies behind the six blanks."""
    k = Kit(arts)
    for x in lay.BP_X[2:]:
        for a in (x - 6.6, x + 5.6):
            bx(k, a, a + 1.0, F + 19, F + 112, 8, 76, "plastic")
        for z in (8, 75):
            bx(k, x - 5.6, x + 5.6, F + 19, F + 112, z, z + 1, "plastic")
        bx(k, x - 5.6, x + 5.6, F + 110, F + 111, 9, 75, "plastic")
    return [k.make("bits_blanks", m["inside"])]


def backplane(m, arts):
    x0, z0, x1, z1 = lay.BP
    k = Kit(arts, (0, lay.BP_Y, 0), FACING_FRONT)
    gateway_boards.sheet(k, "bp", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], lay.BP, "edge")
    for x in lay.BP_X:
        k.at(x, 40, 0).box(5, 42, 7, "black", z=0.1, taper=0.3)
        k.box(1.4, 36, 0.05, "dark", z=7.1)
        k.at(x + 8.9, 42, 0).box(5.4, 38, 0.05, "dark", z=0.02)  # openings for the air between the sockets
    r = Kit(arts, (0, lay.BP_Y + 1.6, 0), FACING_REAR)
    for x in (110.0, 170.0):
        r.at(-x, 62, 0).box(44, 9, 10, "black", z=0.1)
    r.at(-84, 40, 0).box(12, 16, 11, "white", z=0.1)
    for x in lay.BP_X[:7]:
        r.at(-(x + 8.9), 30, 0).box(5.4, 38, 0.05, "dark", z=0.02)
    return [q.make("bits_bp", m["inside"]) for q in (k, r)]


# --- I/O assembly ---------------------------------------------------------------------------------------------


def io_board(m, arts):
    """Backplane with three PCI-X slots, standing in the long slot of the system board."""
    k = Kit(arts, (lay.RISER_X, 0, 0), FACING_RIGHT)
    gateway_boards.sheet(k, "riser", lay.RISER, lay.RISER_BOX, "gilt")
    a, b = lay.RISER_Y
    for z in lay.RISER_SLOTS:
        k.at((a + b) / 2, z, 0).box(b - a, 7.6, 11, "pcix", z=0.1, top="s:pcix")
    for y, z in lay.YELLOW:
        k.at(y, z, 0).box(20, 20, 3, "yframe", z=0.1)
        for q in range(4):
            k.box(13, 2.2, 8, "ink", y=(q - 1.5) * 3.6, z=3)
        for s in (-1, 1):
            k.box(1.6, 20, 6, "yframe", x=s * 9.2, z=3)
    for y, z, w, h, c in (
        (60, 60, 12, 8, "chip"),
        (62, 40, 9, 9, "chip"),
        (140, 60, 8, 6, "chip"),
        (298, 40, 8, 26, "ink"),
    ):
        k.at(y, z, 0).box(w, h, 2.2, c, z=0.1)
    for y, z in (
        (76, 73),
        (76, 62),
        (76, 51),
        (76, 40),
        (132, 74),
        (142, 74),
        (132, 40),
        (142, 30),
        (292, 72),
        (292, 60),
        (126, 28),
    ):
        k.at(y, z, 0).tube([(4, 0), (4, 8.6), (3.5, 9)], "alu", "z", 12)
    return [k.make("bits_io", m["inside"])]


def io_cage(m, arts):
    """Black sheet above the cards, plate with three blue card holders in front, three blue knobs at the slot covers."""
    k, z = Kit(arts), 80.6
    pts = [(90, -18), (207, -18), (207, 84), (150, 150), (150, 304), (90, 304)]
    out = [sheet("iosheet", pts, [], z + 0.9, z, m["black"], "z", back=True)]
    pic(k, "io", (147, 32, z + 0.96), (1, 0, 0), (0, 1, 0), 84, 48)
    holes = [rect(100 + 13 * i, 106 + 13 * i, 21, 28) for i in range(8)]
    out.append(sheet("iofront", rect(92, 207, 18, z), holes, -18.6, -17.6, m["galvrear"], "y", back=True))
    bx(k, 150, 207, -17.5, -12, 18, 19, "sheet")
    for h in lay.RISER_SLOTS:  # card holders: a channel with a pressed bar and a grip at the outer end
        bx(k, 128, 196, -17.5, -10, h - 5.4, h - 3.6, "guide")
        bx(k, 128, 196, -17.5, -10, h + 3.6, h + 5.4, "guide")
        bx(k, 128, 180, -16, -13.4, h - 1.4, h + 1.4, "guided")
        bx(k, 184, 206, -17.5, -7, h - 3.4, h + 3.4, "guide")
    for h in lay.RISER_SLOTS:
        w = Kit(arts, (187, 298, h), FACING_RIGHT)
        w.at().tube([(3, -4), (3, 0.4), (6, 0.6), (6.4, 4), (6, 10), (4.6, 11.4)], "guide", "z", 10)
        add(k, w)
    bx(k, 184.6, 185.6, 284, 305.8, 20, z, "sheet")  # upright that carries the knobs
    return [*out, k.make("bits_iocage", m["inside"])]


# --- power -------------------------------------------------------------------------------------------------------


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = -209.0, -122.8, lay.PSU_Y, 313.4, 28.8, 78.2
    k, cx = Kit(arts), -165.8
    out = [slab("psu", x0, x1, y0, y1, z0, z1, m["galv"])]
    pic(k, "psul", (cx, 204, z1 + 0.06), (0, -1, 0), (1, 0, 0), 118, 55)
    pic(k, "grille", (cx, y0 - 0.06, 60), (1, 0, 0), (0, 0, 1), 80, 34)
    bx(k, cx - 32, cx + 32, y0 - 7, y0, 35, 36.6, "pcbg")  # contact edge
    for i in range(20):
        bx(k, cx - 30 + 3.1 * i, cx - 28 + 3.1 * i, y0 - 7, y0 - 0.4, 36.6, 36.7, "gilt")
    for x, y in ((-202, 262), (-130, 262), (-130, 134), (-202, 134)):
        k.at(x, y, z1).screw(2.6, 0, 0.6)
    return [*out, k.make("bits_psu", m["inside"])]


def power_board(m, arts):
    """Upright board between the supplies and the system board, and the shelf of the supplies. Only its socket is seen on a photo."""
    x0, z0, x1, z1 = lay.PB
    k = Kit(arts, (0, lay.PB_Y, 0), ((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    gateway_boards.sheet(k, "pb", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], lay.PB, "edge")
    k.at(lay.POWER[0], 23, 0).box(92, 4.4, 1.4, "gilt", z=-1.5)
    r = Kit(arts, (0, lay.PB_Y + 1.6, 0), FACING_REAR)
    for x in (165.8, 75.0):
        for h in (32.6, 38.8):  # mouth for the supply's contact edge
            r.at(x, h, 0).box(70, 2.6, 10, "black", z=0.05)
        for s in (-1, 1):
            r.at(x + s * 34, 35.7, 0).box(2, 3.6, 10, "black", z=0.05)
    w = Kit(arts)  # goes on from the sheet metal at the rear, which the closed model has
    bx(w, -211, -30, PSU_FLOOR, B - 90, 26.2, 27.2, "sheet")
    for x in (-211.6, -30.0):
        bx(w, x, x + 1.0, PSU_FLOOR, B - 90, 27.2, 60, "sheet")
    return [q.make("bits_pb", m["inside"]) for q in (k, r, w)]


PSU_FLOOR = 119.4


# --- drive and cables ---------------------------------------------------------------------------------------------


def optical(m, arts):
    k = Kit(arts)
    x0, x1, y0, y1 = -193.4, -64.2, F + 5, -204.0
    bx(k, x0, x1, y0, y1, 4.6, 17.2, "shroud")
    pic(k, "dvdl", ((x0 + x1) / 2, (y0 + y1) / 2, 17.26), (1, 0, 0), (0, 1, 0), 118, 108)
    bx(k, -150, -108, y1, y1 + 4, 6, 12, "black")
    return [k.make("bits_dvd", m["inside"])]


def cable_sas(m, arts):
    """Two SAS cables AB419-67013 from the sockets beside the I/O slot, under the fans, to the disk backplane."""
    k, y = Kit(arts), lay.BP_Y + 1.6
    for i, (sx, a, b, _) in enumerate(lay.SAS):
        c, d, bpx = (a + b) / 2, 8.0 * i, (110.0, 170.0)[i]
        z = lay.ZB + 11.2
        bx(k, sx - 5, sx + 5, a + 2, b - 2, z, z + 5, "black")
        bx(k, sx + 5, sx + 9, a + 6, b - 6, z - 9, z + 4, "black")
        k.at().lead(
            [
                (sx + 7, c - 8, z - 4),
                (sx + 15 + d, c - 26, z - 7),
                (108 + d, 60, 8),
                (108 + d, -30, 6),
                (108 + d, -120, 6),
                (112 + d, -146, 9),
                (bpx - 9, -160, 26 + d),
                (bpx - 5, -166, 48),
                (bpx - 4, y + 17, 60),
            ],
            4.0,
            "sleeve",
            8,
            4,
        )
        bx(k, bpx - 21, bpx + 21, y + 10.2, y + 17, 56, 68, "black")
        for q in (-1, 1):
            bx(k, bpx + q * 22 - 1, bpx + q * 22 + 1, y + 9, y + 16, 59, 65, "steel")
        k.at().wire([(108 + d, -20, 6), (108 + d, -56, 6)], 4.4, "tag", 8)
    return [k.make("bits_sas", m["inside"])]


def cable_power(m, arts):
    """Short power lead from the corner of the system board to the disk backplane."""
    k, y = Kit(arts), lay.BP_Y + 1.6
    for i in range(8):
        a, b = (i % 4 - 1.5) * 2.4, (i // 4) * 3.0
        k.at().lead(
            [
                (91 + b, -139 + a * 1.6, 30),
                (90 + b, -140 + a * 1.4, 38),
                (88 + b, -155 + a * 0.6, 42),
                (84 + a * 0.6, -161, 42 + b),
                (84 + a, y + 20, 40 + b),
            ],
            1.0,
            ("wred", "wyellow", "wblack", "wblack")[i % 4],
            5,
            4,
        )
    bx(k, 88.2, 97.4, -149.4, -128.6, 21.2, 31, "white")
    bx(k, 78.4, 89.6, y + 11.2, y + 21, 33, 48, "white")
    return [k.make("bits_power", m["inside"])]
