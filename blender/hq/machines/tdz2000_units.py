"""Inside of the TDZ 2000 apart from its boards: frame, power supply, drives and fans. What the press picture and the
1997 video show is followed; hidden sides are estimates (tdz2000.sources.md, "Inside"). Tower frame of tdz2000_dim.py."""

import geo

from machines import tdz2000_dim as dim
from machines import tdz2000_layout as lay
from machines.dc5800_units import bx, pic
from machines.dl380g9_kit import block, disc, rect, sheet
from machines.tdz2000_board import Kit
from machines.tdz2000_door import CD, DRIVE_X, FD
from machines.tdz2000_rear import FAN, REAR

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
LEFT = (-1, 0, 0)
RING = [
    (86, 24),
    (500, 24),
    (500, 518),
    (161, 518),
    (161, 352),
    (25, 352),
    (25, 218),
    (86, 218),
]  # opening of the left side
SUPPLY_OUT = (-38.0, 352.0, 312.0)  # where the leads leave the supply


def frame(m, arts):
    """Zinc-plated frame: floor, roof, the wall the board stands on, the open left side, the cage of the front bays."""
    z = m["zinc"]
    out = [
        sheet("floor", rect(-90, 90, 24, REAR - 1.4), [], dim.CASE_LOW, dim.CASE_LOW + 1.2, z, "z"),
        sheet("roof", rect(-90, 90, 24, REAR - 1.4), [rect(-60, -20, 60, 72, 2), rect(20, 60, 60, 72, 2)], dim.ROOF - 1.2, dim.ROOF, z, "z"),
        sheet("tray", rect(24, REAR - 1.4, dim.CASE_LOW + 1, dim.ROOF - 1), [rect(240, 380, 380, 500, 6, 2)], 87.0, 88.2, z, "x"),
        sheet("ring", rect(24, REAR - 1.4, dim.CASE_LOW + 1, dim.ROOF - 1), [RING, rect(70, 104, 440, 456), rect(70, 104, 396, 412), *[disc(140, q, 3.2, 10) for q in (372, 400, 430, 460, 490)]], -90.0, -88.8, z, "x"),
        sheet("ring_front", rect(-88, 87, 16, 218), [disc(*lay.FAN_FRONT, 56, 32)], 24.0, 25.2, z, "y"),
    ]  # fmt: skip
    for s in (-1, 1):  # cage of the 5.25-inch bays
        out.append(
            sheet(
                "bay_wall",
                rect(14, 160, 356, 519),
                [rect(60, 110, 380, 392, 2), rect(60, 110, 425, 437, 2)],
                s * 75.0,
                s * 76.0,
                z,
                "x",
            )
        )
    out.append(sheet("bay_floor", rect(-75, 75, 26, 160), [], 355.0, 356.0, z, "z"))
    for q in range(5):  # hooks for the side panel along the top and bottom of the opening
        out.append(block("hook", -92.4, -90.0, 180 + 66 * q, 196 + 66 * q, 519.0, 520.4, z))
    k = Kit(arts)
    bx(k, -30, 70, 88, 97, 24, 206, "nylon")  # white guide for the front ends of long cards
    for i in range(7):
        bx(k, -30, 70, 97, 103, 40 + 20.1 * i, 42 + 20.1 * i, "nylon")
        bx(k, -30, 70, 97, 103, 48 + 20.1 * i, 50 + 20.1 * i, "nylon")
    for q in lay.SCREWS:  # posts under the board
        k.at(83.6, lay.BY - q[0], q[1]).tube([(3.0, 0), (3.0, 3.2)], "tin", "x", 8)
    bx(k, -88, -60, 168, 199.5, 494, 518, "nylon")  # white box with the lid switch
    pic(k, "l_base", (-88.1, 184, 506), (0, -1, 0), Z, 22, 11)
    for i, col in enumerate(("red", "red")):
        pts = [
            (-92.6, 172 - 4 * i, 508),
            (-92.6, 120, 510 - 5 * i),
            (-92.6, 60 + 5 * i, 496),
            (-92.6, 40 + 4 * i, 430),
            (-92.6, 32 + 4 * i, 354),
        ]
        k.at().lead(pts, 0.9, col, 5, 4)
    return [*out, k.make("bits_frame", m["inside"])]


def brace(m, arts):
    """Slotted shelf between the cards and the supply."""
    holes = [rect(-70 + 30 * i, -54 + 30 * i, 230 + 46 * j, 262 + 46 * j, 3, 2) for i in range(4) for j in range(5)]
    out = [sheet("brace", rect(-86, 60, 212, 492), holes, lay.BRACE_Z - 1.2, lay.BRACE_Z, m["zinc"], "z")]
    return [*out, block("brace_lip", -86, -85, 212, 492, lay.BRACE_Z - 10, lay.BRACE_Z - 1.2, m["zinc"])]


def supply(m, arts):
    """Zinc box behind the rear face of the closed model."""
    x0, x1, y0, y1, z0, z1 = lay.SUPPLY
    k = Kit(arts)
    bx(k, x0, x1, y0, y1 - 0.6, z0, z1, "shell")
    pic(k, "vent_s", (-20, y0 - 0.08, 262), X, Z, 52, 46)
    pic(k, "vent", (x0 - 0.08, 446, 312), (0, -1, 0), Z, 96, 70)
    pic(k, "l_supply", (x0 - 0.08, 376, 296), (0, -1, 0), Z, 40, 48)
    sx, _y, sz = SUPPLY_OUT
    k.at(sx, y0, sz).tube([(16, 0.5), (16, -2.0), (12, -3.0)], "sblack", "y", 20)
    for z in (z0 + 8, z1 - 8):
        k.at(x0, y0 + 14, z).tube([(3, 0), (3, -1.4), (1.8, -2)], "tin", "x", 10)
        bx(k, x0 - 1.4, x0, y1 - 34, y1 - 4, z - 6, z + 6, "shelld")
    return [k.make("bits_supply", m["inside"])]


# --- drives ---------------------------------------------------------------------------------------------------


def cdrom(m, arts):
    k = Kit(arts)
    z0, z1 = CD[0] + 0.8, CD[1] - 0.6
    bx(k, -DRIVE_X, DRIVE_X, 11.2, lay.CAGE_Y - 4, z0, z1, "drivetop")
    pic(k, "l_cd", (0, 108, z1 + 0.06), X, Y, 96, 60)
    y = lay.CAGE_Y - 4
    bx(k, -27, 31, y, y + 5.5, z0 + 5, z0 + 14, "sblack")
    bx(k, -62, -40, y, y + 5.5, z0 + 5, z0 + 15, "nylon")
    bx(k, 44, 60, y, y + 5.5, z0 + 5, z0 + 13, "sblack")
    return [k.make("bits_cd", m["inside"])]


def floppy(m, arts):
    k = Kit(arts)
    z0, z1 = FD[0] + 1.4, FD[1] - 1.6
    bx(k, -70.0, 30.8, 12.2, 158, z0, z1, "drivetop")
    pic(k, "l_fd", (-20, 100, z1 + 0.06), X, Y, 50, 26)
    bx(k, -44, 2, 158, 164, z0 + 5, z0 + 14, "sblack")
    bx(k, -66, -54, 158, 163, z0 + 4, z0 + 10, "nylon")
    for s, a, b in ((-1, -72.8, -70.4), (1, 31.2, 72.8)):  # bracket that fills the wider bay
        bx(k, a, b, 14, 150, z0, z0 + 1.4 if s > 0 else z1, "shell")
    bx(k, 71.4, 72.8, 14, 150, z0, z1, "shell")
    return [k.make("bits_fd", m["inside"])]


def disk_cage(m, arts):
    """Four places for 3.5-inch disks, two of them filled."""
    k = m["zinc"]
    x0, x1 = lay.DISK_X
    out = []
    for x, s in ((x0 - 0.6, -1), (x1 + 0.6, 1)):
        holes = [rect(50, 90, q, q + 14, 2, 2) for q in (229, 264, 283 + 16, 334)]
        out.append(sheet("cage_wall", rect(30, 150, 221, 346), holes, x, x + s, k, "x"))
    for z in (220.0, 346.0):
        out.append(sheet("cage_end", rect(x0 - 1.6, x1 + 1.6, 30, 150), [], z, z + 1.0, k, "z"))
    out.append(block("cage_arm", x1 + 1.6, 86.0, 32, 60, 345.0, 346.0, k))
    return out


def disk(m, arts, i):
    x0, x1 = lay.DISK_X
    y0, y1 = lay.DISK_Y
    z = lay.DISK_Z[i]
    k = Kit(arts)
    bx(k, x0, x1, y0, y1, z + 3.0, z + 21.0, "hdd")
    bx(k, x0 + 3, x1 - 3, y0 + 3, y1 - 12, z + 21.0, z + 25.4, "hddt")
    pic(k, "l_disk", ((x0 + x1) / 2, y0 + 62, z + 25.46), X, Y, 78, 60)
    k.at().quad(
        [(x0 + 1, y1 - 1, z + 2.9), (x1 - 1, y1 - 1, z + 2.9), (x1 - 1, y0 + 1, z + 2.9), (x0 + 1, y0 + 1, z + 2.9)],
        "disk_pcb",
    )
    bx(k, x0 + 24, x0 + 88, y1, y1 + 6, z + 5, z + 14, "sblack")
    bx(k, x0 + 2, x0 + 21, y1, y1 + 6, z + 4, z + 14, "nylon")
    return [k.make("bits_disk", m["inside"])]


def fan(m, arts, rear):
    """Body behind the rear guard, or the whole front fan."""
    k = Kit(arts)
    if rear:
        cx, cz, y0, y1 = FAN[0], FAN[1], REAR - 38, REAR - 27.4
        k.at(cx, y0, cz).tube([(52, 0), (59, 0), (59, y1 - y0)], "sblack", "y", 32)
        k.at(cx, y0 - 0.1, cz).tube([(20, 0), (20, -1.5), (18, -2)], "slot", "y", 20)
        spokes = y0 - 1.6
    else:
        cx, cz = lay.FAN_FRONT
        y0, y1 = 26.0, 51.0
        for a, b, c, d in ((-60, 60, 56, 60), (-60, 60, -60, -56), (-60, -56, -56, 56), (56, 60, -56, 56)):
            bx(k, cx + a, cx + b, y0, y1, cz + c, cz + d, "sblack")
        k.at(cx, y0 + 4, cz).tube([(20, 0), (20, 19), (18, 20)], "slot", "y", 20)
        for i in range(7):
            q = geo.math.radians(360 / 7 * i)
            k.at(cx, y1 - 13, cz, ry=-360 / 7 * i).box(37, 16, 1.6, "sblack", x=36, z=0)
            assert q >= 0
        spokes = y1 - 3
    for i in range(4):
        k.at(cx, spokes, cz, ry=45 + 90 * i).box(40, 2.4, 4, "sblack", x=38 if not rear else 32, z=-2)
    return [k.make("bits_fan", m["inside"])]
