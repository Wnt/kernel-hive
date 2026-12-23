"""Case, power supply, cooling, drives and cables inside the Dell Dimension XPS T500, in the tower's own frame.
Places are in xpst_layout.py; sources: xpst.sources.md, "Inside"."""

import math

from machines import xpst_layout as lay

MOLEX = ((-47, 236, 388), (-50, 150, 192))  # plugs of the optical drive and of the disk: rear end, top end


def spot(p, d, out=0.0):
    """Point in front of a place of the system board."""
    a, h = lay.place(p, d)
    return lay.BOARD_X - out, lay.Y0 + h, lay.Z0 + a


def turned(k, x, y, z, prof, col, side=-1, n=12):
    """Turned part that looks to -X (side -1) or +X."""
    k.at(x, y, z, 0, 90 * side).tube(prof, col, "z", n)
    k.at()


SCREW = [(3.4, 0), (3.4, 1.0), (2.0, 1.9)]


# --- chassis --------------------------------------------------------------------------------


def chassis(k):
    y0, y1, z0, z1 = lay.WALL
    k.bx(79.0, 79.8, y0, y1, z0, z1, "zinc", xn="wall")
    f0, f1, x0, x1 = lay.FLOOR
    x0 = -63.5  # beside the lip of the cover
    n = k._add([(x0, f0, 29.8), (x1, f0, 29.8), (x1, f1, 29.8), (x0, f1, 29.8)])
    u0, v0, u1, v1 = k.rects["floor"][0]
    # the print has the front at its right and the open side at its top
    v0 += (v1 - v0) * (x0 - lay.FLOOR[2]) / (x1 - lay.FLOOR[2])
    k.poly([n, n + 1, n + 2, n + 3], [(u1, v1), (u1, v0), (u0, v0), (u0, v1)])
    # front wall: open towards the cage and the diskette drive
    k.bx(-78, 79, 33.4, 34.4, 30.2, 234, "zinc", yn="front")
    k.bx(30, 79, 33.4, 34.4, 234, 278, "zinc")
    k.bx(76, 79, 33.4, 34.4, 278, 428, "zinc")
    # bright flange along the front of the open side, with the seat of the beam
    k.bx(-78.2, -77.4, 34, 54, 30.4, 276, "zinc")
    for z in (264, 252, 60):
        k.bx(-78.3, -78.2, 38, 42, z, z + 7, "chip")
    k.bx(-78.2, -77.4, 407, 427, 30.4, 224, "zinc")  # flange at the rear
    k.bx(-78.2, -77.4, 414, 427, 224, 336, "zinc")
    for z in (176, 96):
        k.bx(-78.3, -78.2, 416, 419, z, z + 20, "chip")
    # lips the cover hooks on to
    k.bx(-78.2, -77.4, 60, 404, 30.0, 30.8, "zinc")
    k.bx(-78.3, -70, 40, 286, 427.0, 428.2, "zinc")
    # rail along the fixed side that the drive cage slides on, and its stop
    k.bx(64, 79, 60, 182, 270, 271.2, "zinc")
    k.bx(64, 65, 60, 182, 271.2, 275, "zinc")
    # clips of pale nylon for the cables, on the floor and on the fixed side
    for x, y in ((-50, 214), (-50, 330), (-66, 262)):
        k.bx(x - 5, x + 5, y - 9, y + 6, 28.4, 33, "nylon")
        k.bx(x - 2, x + 2, y - 12, y + 10, 33, 36, "nylon")
    for y, z in ((262, 402), (246, 352)):
        k.bx(70, 79, y - 4, y + 4, z - 3, z + 3, "nylon")
        k.bx(66, 71, y - 10, y + 6, z - 5, z + 5, "nylon")
    # shelf that carries the power supply
    k.bx(20, 79, 392, 428, 339.2, 340.4, "zinc")


# --- power supply -----------------------------------------------------------------------------


def supply(k):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    k.bx(x0, x1, y0, y1, z0, z1, "psu", xn="psu_side")
    k.quad(
        [(-42, y0 + 104, z0 - 0.2), (54, y0 + 104, z0 - 0.2), (54, y0 + 44, z0 - 0.2), (-42, y0 + 44, z0 - 0.2)],
        "psu_label",
    )
    k.quad(
        [(-64, y0 + 68, z0 - 0.2), (-64, y0 + 24, z0 - 0.2), (-52, y0 + 24, z0 - 0.2), (-52, y0 + 68, z0 - 0.2)][::-1],
        "sticker",
    )
    # front end: slits, the bush of the leads
    for i in range(14):
        k.bx(8 + 4.2 * i, 10.4 + 4.2 * i, y0 - 0.15, y0, 352, 416, "chip")
    k.bx(-62, -30, y0 - 2.4, y0, 366, 392, "chip")
    for x, z in ((-70, 422), (68, 422), (68, 346)):
        k.at(x, y0, z).tube([(2, -1.8), (3.2, -0.9), (3.2, 0)], "steel", "y", 10)
    # rear end: ring of slots of its own fan shows through the case; the plate round the mains inlet is the closed model's
    k.at(-23.4, y1 + 0.1, 384).tube([(41, 0), (41, 0.15)], "chip", "y", 32)
    k.tube([(17, 0), (17, 0.5)], "black", "y", 24)
    for i in range(7):  # blades of its fan
        k.at(-23.4, y1 + 0.3, 384, 0, 0)
        t = 2 * math.pi * i / 7
        a = k._add(
            [(r * math.cos(t + d), 0, r * math.sin(t + d)) for r, d in ((17, 0), (39, -0.3), (39, 0.25), (17, 0.5))]
        )
        k.poly([a, a + 1, a + 2, a + 3][::-1], "hdblack")
    k.at()


# --- cooling ----------------------------------------------------------------------------------


def duct(k):
    """Shiny black hood over the processor and the fan: flat near side with cut corners, walls running in to the board."""
    x0, x1 = lay.DUCT_X
    pts = lay.DUCT
    m = len(pts)
    t = 1.8
    cy, cz = 372, 275
    ins = [(y + (t * 1.4 if y < cy else -t * 1.4), z + (t if z < cz else -t)) for y, z in pts]
    a = k._add([(x0, y, z) for y, z in pts])
    b = k._add([(x1, y, z) for y, z in pts])
    c = k._add([(x0 + t, y, z) for y, z in ins])
    d = k._add([(x1, y, z) for y, z in ins])
    k.poly([a + i for i in range(m)][::-1], "duct")
    k.poly([c + i for i in range(m)], "duct")
    for i in range(m):
        j = (i + 1) % m
        if i == m - 1:  # open towards the fan
            continue
        k.poly([a + i, a + j, b + j, b + i], "duct")
        k.poly([c + i, d + i, d + j, c + j], "duct")
        k.poly([b + i, b + j, d + j, d + i], "duct")
    turned(k, x0, 377, 282, [(7, 0), (7, 0.3)], "chip", n=24)
    turned(k, x0 - 0.3, 377, 282, [(2.2, 0), (2.2, 0.3)], "zincdark", n=12)
    for z in (328, 238):  # tabs that snap on to the fan's housing
        k.bx(x0, x0 + 0.9, 404, 416, z, z + 14, "duct")


def fan(k):
    """Black housing on two buttons at the rear, 92 mm fan, bright wire guard in front."""
    cx, cz = lay.FAN
    y0, y1 = lay.FAN_Y
    r, h, n = 43.0, 46.0, 32
    ring = [(math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    square = [(c / max(abs(c), abs(s)) * h, s / max(abs(c), abs(s)) * h) for c, s in ring]
    rows = []
    for y in (y0, y1):
        rows.append(
            (k._add([(cx + r * c, y, cz + r * s) for c, s in ring]), k._add([(cx + u, y, cz + v) for u, v in square]))
        )
    for i in range(n):
        j = (i + 1) % n
        (a, b), (c, d) = rows
        k.poly([a + i, b + i, b + j, a + j][::-1], "black")
        k.poly([c + i, d + i, d + j, c + j], "black")
        k.poly([a + i, a + j, c + j, c + i][::-1], "black")
        k.poly([b + i, b + j, d + j, d + i], "black")
    k.at(cx, y0 + 3, cz).tube([(18, 0, "black"), (18, 16), (14, 17.5)], "black", "y", 24)
    k.at()
    for i in range(7):  # blades set at an angle
        t = 2 * math.pi * i / 7
        q = []
        for rad, dt in ((17, 0.34), (41, 0.26)):
            q.append(
                [(cx + rad * math.cos(t + s * dt), y0 + 12 + s * 6, cz + rad * math.sin(t + s * dt)) for s in (-1, 1)]
            )
        a = k._add([q[0][0], q[1][0], q[1][1], q[0][1]])
        k.poly([a, a + 1, a + 2, a + 3], "chip")
        a = k._add([q[0][0], q[1][0], q[1][1], q[0][1]])
        k.poly([a + 3, a + 2, a + 1, a], "chip")
    # wire guard: rings and four arms to the screws
    for rad in (9, 17, 25, 33, 41):
        pts = [
            (cx + rad * math.cos(2 * math.pi * i / 28), y0 - 3, cz + rad * math.sin(2 * math.pi * i / 28))
            for i in range(29)
        ]
        k.wire(pts, 0.75, "chrome", 5)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.wire(
            [(cx + 6 * c, y0 - 4, cz + 6 * s), (cx + 43 * c, y0 - 4, cz + 43 * s), (cx + 55 * c, y0 - 1, cz + 55 * s)],
            0.9,
            "chrome",
            5,
        )
        k.at(cx + 56.5 * c, y0 - 2, cz + 56.5 * s).tube([(2.4, 0), (3.4, 0.8), (3.4, 2)], "chip", "y", 10)
        k.at().wire([(cx + 18 * c, y1 - 2, cz + 18 * s), (cx + 45 * c, y1 - 2, cz + 45 * s)], 2.2, "black", 6)
    # motor plate with its label, seen from the rear
    k.at(cx, y1 - 5, cz).tube([(21, 0), (21, 4.6)], "black", "y", 28)
    u0, v0, u1, v1 = k.rects["fan_label"][0]
    p = [(20 * math.cos(-t), 20 * math.sin(-t)) for t in (2 * math.pi * i / 28 for i in range(28))]
    q = k._add([(a, 4.7, b) for a, b in p])
    k.poly(
        [q + i for i in range(28)][::-1],
        [((u0 + u1) / 2 - a / 44 * (u1 - u0), (v0 + v1) / 2 + b / 44 * (v1 - v0)) for a, b in p][::-1],
    )
    k.at()
    # housing between fan and rear panel
    w, top, low = 49.0, cz + 47.5, cz - 48.5
    y2 = 413.0
    k.bx(cx - w, cx - w + 2, y0 + 4, y2, low, top, "duct")
    k.bx(cx + w - 2, cx + w, y0 + 4, y2, low, top, "duct")
    k.bx(cx - w, cx + w, y0 + 4, y2, low, low + 2, "duct")
    k.bx(cx - w, cx + w, y0 + 4, y2, top - 1.4, top, "duct")
    for x in (cx - 30, cx + 30):  # buttons that snap into the rear panel
        k.at(x, 413, low + 8).tube([(5, 0), (5, 11), (3, 14)], "duct", "y", 12)
        k.at(x, 413, top - 8).tube([(5, 0), (5, 11), (3, 14)], "duct", "y", 12)
    k.at()
    x, y, z = spot(*lay.FANPLUG, 9)
    k.twist(
        [
            (cx + 44, y0 + 2, cz + 40),
            (36, 366, 327),
            (50, 330, 331),
            (56, 280, 330),
            (x + 1, y + 6, z + 6),
            (x + 1, y, z),
        ],
        0.75,
        ("wred", "wblue"),
        16,
    )
    k.bx(x, x + 6, y - 5, y + 5, z - 2.6, z + 2.6, "white")


# --- drives -----------------------------------------------------------------------------------


def drive_cage(k):
    """Bright box of three bays: one drive with its face in front, the two lower bays empty."""
    y0, y1, z0, z1 = lay.CAGE
    x0, x1 = -76.9, 76.0
    k.bx(x0, x0 + 1, y0, y1, z0, z1, "zinc", xn="cage")
    k.bx(x1 - 1, x1, y0, y1, z0, z1, "zinc")
    k.bx(x0, x1, y0, y1, z0, z0 + 1, "zinc")
    k.bx(x0, x1, y0, y1, z1 - 1, z1, "zinc")
    k.bx(x0 - 0.9, x0, y1 - 8, y1 - 3, z0 + 18, z1 - 10, "zinc")  # folded rear edge
    for z in (z0 + 13, z1 - 9):
        k.bx(x0 - 1.1, x0, y1 - 16, y1 - 2, z, z + 2, "zinc")
    k.bx(x0 - 0.6, x0, y0 + 4, y1, z0 - 0.4, z0 + 3.4, "zinc")
    for z in (387, 295):  # latches that spring out along the front edge
        k.bx(x0 - 2.1, x0 - 1.5, y0 + 6, y0 + 20, z, z + 22, "zinc")
        k.bx(x0 - 2.1, x0, y0 + 19.4, y0 + 20, z, z + 22, "zinc")
    for s, x in ((1, x0 + 1), (-1, x1 - 1)):  # shelves pressed in from both sides
        for z in (z1 - 54, z0 + 48, z0 + 23):
            for y in (y0 + 18, y0 + 96):
                k.bx(*sorted((x, x + s * 5)), y, y + 13, z, z + 0.8, "zinc")
    for y in (159, 77):
        turned(k, x0, y, z1 - 36, SCREW, "steel")


def optical(k):
    x0, x1, y0, y1, z0, z1 = lay.OPTICAL
    k.bx(x0, x1, y0, y1, z0, z1, "lid", yp="cd_rear")
    k.bx(x0 - 0.3, x1 + 0.3, y0 + 14, y1 - 8, z1 - 3, z1 + 0.2, "lid")
    for name, a, b, c, d in (("cd_label", -56, 56, 60, 122), ("laser", -31, 31, 150, 188)):
        k.quad([(a, c, z1 + 0.3), (b, c, z1 + 0.3), (b, d, z1 + 0.3), (a, d, z1 + 0.3)], name)
    k.bx(x0 + 6, x1 - 6, y0 + 12, y1 - 6, z0 - 0.4, z0, "zincdark")
    for x in (x0 + 12, x1 - 12):
        for y in (y0 + 22, y1 - 16):
            k.at(x, y, z0 - 0.4, 0, 180).tube([(2.6, 0), (2.6, 0.5), (1.6, 1)], "steel", "z", 8)
    k.at()


def floppy(k):
    x0, x1, y0, y1, z0, z1 = lay.FLOPPY_BOX
    k.bx(x0, x1, y0, y1, z0, z1, "lid", xn="floppy_side")
    k.bx(x0 + 4, x1 - 4, y0 + 8, y1 - 4, z1, z1 + 0.6, "crystal")
    k.quad([(-62, 92, z1 + 0.7), (-18, 92, z1 + 0.7), (-18, 104, z1 + 0.7), (-62, 104, z1 + 0.7)], "sticker")
    k.bx(-44, 4, y1, y1 + 6, z0 + 4, z0 + 11, "black")
    k.bx(8, 23, y1, y1 + 5, z0 + 4, z0 + 11, "nylon")
    k.bx(x0 + 3, x1 - 3, y0 + 26, y1 - 2, z0 - 0.6, z0, "pcbg")
    k.at(-16, 106, z0 - 0.6, 0, 180).tube([(17, 0), (17, 0.8), (6, 1.0)], "steel", "z", 24)
    k.at()


def bracket(k):
    """Empty tray for a second hard drive: near side, floor and far side of thin steel (U1)."""
    y0, y1, z0, z1 = lay.BRACKET
    k.bx(-77.4, -76.6, y0, y1, z0, z1, "zinc", xn="bracket", xp="zinc")
    k.bx(-76.6, 25.4, y0, y1, z0, z0 + 0.8, "zinc")
    k.bx(25.4, 26.2, y0, y1, z0, z1 - 6, "zinc")
    k.bx(-76.6, 26.2, y0, y0 + 0.8, z0, z1 - 10, "zinc")
    k.bx(-78.6, -77.4, y1 - 14, y1 - 4, z1 - 5, z1 - 1, "zinc")


def disk(k):
    """Drive standing on edge in the front of the card guide, its board towards the front (manual); label in own words."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k.bx(x0, x1, y0 + 3, y1 - 2, z0, z1, "hdblack")
    k.bx(x0 + 3, x1 - 3, y1 - 2, y1, z0 + 4, z1 - 12, "lid")
    y = y1 + 0.1
    k.quad([(x0 + 20, y, z0 + 24), (x0 + 20, y, z0 + 118), (x0 + 82, y, z0 + 118), (x0 + 82, y, z0 + 24)], "disk_label")
    k.at((x0 + x1) / 2, y1, z0 + 66).tube([(6, 0), (6, 0.05)], "steel", "y", 20)
    for x in (x0 + 7, x1 - 7):
        for z in (z0 + 10, z0 + 70, z1 - 18):
            k.at(x, y1, z).tube([(2.6, 0), (2.6, 0.5), (1.6, 0.9)], "steel", "y", 8)
    k.at()
    k.bx(x0 + 3, x1 - 3, y0 + 1.2, y0 + 2.8, z0 + 26, z1 - 1, "pcbg")
    for x, z, w, d in ((-58, 118, 20, 20), (-26, 126, 14, 14), (0, 112, 14, 20), (-30, 86, 9, 12), (4, 88, 10, 7)):
        k.bx(x, x + w, y0 - 0.2, y0 + 1.2, z, z + d, "chip")
    k.bx(-22, 34 - 8, y0 + 5, y0 + 13, z1 - 4, z1 + 3, "black")
    k.bx(-72, -51, y0 + 5, y0 + 14, z1 - 4, z1 + 3, "nylon")
    k.bx(-46, -30, y0 + 5, y0 + 12, z1 - 4, z1 + 3, "black")
    for z in (z0 + 16, z0 + 60, z1 - 26):
        turned(k, x0, y0 + 9, z, [(2.0, 0), (2.0, 0.12)], "chrome", n=8)
