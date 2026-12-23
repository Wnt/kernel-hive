"""Units inside the FM TOWNS 2F: power supply, fan, diskette drives, CD unit, front electronics, loudspeaker, battery, leads.
Tower's own frame. Sources and estimates: fmtowns.sources.md, "Inside"."""

import math

import geo

from machines import fmtowns_layout as lay
from machines.fmtowns_open_boards import FRONT, LEFT, REAR, RIGHT, Kit, feet, sheet

FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def kit(arts, origin=(0, 0, 0), axes=FLAT):
    return Kit(arts["in"], origin, axes)


# --- power supply -------------------------------------------------------------------------------------

BX0, BX1, BY0, BY1, BZ0, BZ1 = lay.PSU
NECK = (363.0, 394.0, 58.0)  # y from, y to, top of the part that holds the mains sockets


def supply_tray(m, arts):
    """The half of the steel box that carries the board: right wall, floor, front and rear ends."""
    s, t = m["supply"], 1.0
    wall = geo.prism(
        "psutray",
        [(BY0, BZ0), (NECK[1], BZ0), (NECK[1], NECK[2]), (BY1, NECK[2]), (BY1, BZ1 - 1.4), (BY0, BZ1 - 1.4)],
        "x",
        BX1 - t,
        BX1,
        s,
    )
    out = [
        wall,
        geo.box(
            "psutray", (BX1 - BX0 - 1.4, NECK[1] - BY0, t), ((BX0 + BX1) / 2 + 0.7, (BY0 + NECK[1]) / 2, BZ0), s, 0
        ),
    ]
    rear = geo.box(
        "psutray", (BX1 - BX0 - 1.4, t, BZ1 - NECK[2] - 1.6), ((BX0 + BX1) / 2 + 0.7, BY1 - t / 2, NECK[2]), s, 0
    )
    holes = [geo.box("t", (5, 9, 14), (-2 + 9 * i, BY1, 68 + 22 * j), None, 0) for i in range(7) for j in range(3)]
    geo.cut(rear, holes, m["black"])
    out.append(rear)
    out.append(geo.box("psutray", (BX1 - BX0 - 1.4, t, 26), ((BX0 + BX1) / 2 + 0.7, NECK[1] - t / 2, BZ0), s, 0))
    k = kit(arts, (0, 0, 0))
    for y, z in ((197, 30), (197, 139), (350, 139), (350, 30)):  # posts of the board
        k.at(BX1 - 1, y, z, 0, -90).tube([(2.6, 0), (2.6, BX1 - 1 - lay.PX - 1.7)], "pin", "z", 8)
    for y0, y1, r, c in ((372, 366, 1.6, "wwhite"), (374, 360, 1.6, "wblack"), (378, 368, 1.3, "wgreen")):
        k.at().lead([(18, 390, 30), (26, y0, 34), (34, y1, 44), (44, 352, 40)], r, c)
    out.append(k.make("bits_psutray", m["inside"]))
    return out


def supply_cover(m, arts):
    """L-shaped cover: the large left side and the top, with slots, square holes and the label."""
    s, t = m["supply"], 1.0
    side = geo.prism(
        "psucover",
        [(BY0, BZ0), (NECK[1], BZ0), (NECK[1], NECK[2]), (BY1, NECK[2]), (BY1, BZ1), (BY0, BZ1)],
        "x",
        BX0,
        BX0 + t,
        s,
    )
    holes = [geo.box("t", (8, 20, 2.6), (BX0, 214 + 34 * i, 130 - 9 * j), None, 0) for i in range(4) for j in range(4)]
    holes += [geo.box("t", (8, 9, 9), (BX0, 208 + 46 * i, 36), None, 0) for i in range(4)]
    geo.cut(side, holes, m["black"])
    top = geo.box("psucover", (BX1 - BX0 - 1.2, BY1 - BY0, t), ((BX0 + BX1) / 2 - 0.1, (BY0 + BY1) / 2, BZ1 - t), s, 0)
    geo.cut(top, [geo.box("t", (3, 30, 8), (50, 218 + 50 * i, BZ1 - 4), None, 0) for i in range(3)], m["black"])
    lid = geo.box(
        "psucover", (BX1 - BX0 - 1.4, NECK[1] - BY1 - 1, t), ((BX0 + BX1) / 2, (NECK[1] + BY1) / 2, NECK[2] - t), s, 0
    )
    k = kit(arts)
    k.at(21, 224, BZ1 + 0.06, 90).label("l_supply", 66, 24)
    for y, z in ((186, 28), (186, 142), (356, 142), (388, 28)):
        k.at(BX0, y, z, 0, -90).screw(2.8, 0, 1.4)
    return [side, top, lid, k.make("bits_psucover", m["inside"])]


# --- fan ---------------------------------------------------------------------------------------------------


def fan(m, arts):
    """80 mm fan in its cream holder, blowing out through the louvre."""
    x, z = lay.FAN
    y0, y1, s = 368.0, 393.0, 80.0
    rim = lambda q, y: geo.xz(geo.rrect(s - 0.4 - 2 * q, s - 0.4 - 2 * q, 5, 3, x, z), y)  # noqa: E731
    frame = geo.loft("fanframe", [rim(0, y0), rim(0, y1)], m["fan"])
    geo.cut(frame, [geo.cylinder("t", 37.6, y0 - 5, y1 + 5, "y", None, (x, z), 40)], m["fan"])
    out = [frame, geo.cylinder("fanhub", 17, y0 + 2, y1 - 3, "y", m["fan"], (x, z), 28, 1.0)]
    for i in range(7):
        a = 2 * math.pi * i / 7
        c, q = math.cos(a), math.sin(a)
        c2, q2 = math.cos(a + 0.55), math.sin(a + 0.55)
        low = [(x + r * c, y0 + 5, z + r * q) for r in (16, 36)] + [(x + r * c2, y1 - 6, z + r * q2) for r in (36, 16)]
        up = [(p[0], p[1] + 1.4, p[2]) for p in low]
        out.append(geo.hull("fanblade", low, up, m["fan"]))
    for i in range(3):
        a = math.radians(30 + 120 * i)
        c, q = math.cos(a), math.sin(a)
        out.append(
            geo.hull(
                "fanarm",
                [
                    (x + r * c + s2 * q * 2, y0 + 0.4, z + r * q - s2 * c * 2)
                    for r, s2 in ((12, -1), (39, -1), (39, 1), (12, 1))
                ],
                [
                    (x + r * c + s2 * q * 2, y0 + 3, z + r * q - s2 * c * 2)
                    for r, s2 in ((12, -1), (39, -1), (39, 1), (12, 1))
                ],
                m["fan"],
            )
        )
    k = m["ivory"]
    for zz, h in ((z - 43.4, 3.0), (z + 40.4, 3.0)):  # holder: two rails, a skirt in front
        out.append(geo.box("holder", (74, 21, h), (x - 1, y0 + 10.5, zz), k, 0.5, 1))
    out += [geo.box("holder", (5, 12, 14), (x + q * 30, y0 - 4, z + 26), k, 0.6, 1) for q in (-1, 1)]
    out.append(geo.box("holder", (76, 2.4, 16), (x - 1, y0 - 1.6, z - 43.4), k, 0.5, 1))
    b = kit(arts, (x, y0 + 1.96, z), FRONT)
    b.at().label("l_fan", 23, 23)
    b.at().tube([(17, -0.8), (17, -0.1), (15.6, 0)], "fan", "z", 28)
    b.at().label("l_fan", 21, 21, 0, 0, 0.06)
    for i, c in enumerate(("wred", "wblack", "wyellow")):
        b.at().lead(
            [(30, 30 + i, -2), (34, 24 + i, 4 + i), (20, 34 + i, 7 + i), (-8, 37 + i, 6), (-24, 34 + i, 5)], 0.7, c
        )
    b.at(-27, 34, 5).box(8, 7, 5, "wwhite")
    out.append(b.make("bits_fan", m["inside"]))
    return out


# --- diskette drives -----------------------------------------------------------------------------------------

DX, DY = -2.0, 10.6
DRIVES = (271.1, 240.5)


def floppy(m, arts, z):
    """Body of one 3.5 inch drive behind the front of the closed model."""
    s, y0, y1 = m["sheet"], DY + 8.8, 156.0
    body = geo.box("fdbody", (101.0, y1 - y0, 18.4), (DX, (y0 + y1) / 2, z + 6.2), s, 0.4, 1)
    under = geo.box("fdbase", (100.0, y1 - y0 - 3, 4.6), (DX, (y0 + y1) / 2 - 1, z + 1.6), m["alu"], 0.4, 1)
    out = [body, under]
    k = kit(arts)
    k.at(DX + 16, 104, z + 24.64).label("l_fdd", 44, 20)
    k.at(DX, 94, z + 1.4, 0, 180).label("drivepcb", 92, 110)
    for x, y, c in ((-30, 60, "sock"), (22, 74, "sock"), (-14, 112, "sock2")):
        k.at(DX + x, y, z + 1.4, 0, 180).box(14, 14, 1.4, c)
    for q in (-1, 1):
        for y in (40, 126):
            k.at(DX + q * 50.6, y, z + 9, 0, 90 * q).screw(2.4, 0, 1.0)
    k.at(DX - 8, y1 + 0.2, z + 3).box(46, 5.6, 7.2, "sock")
    k.at(DX - 8, y1 + 3.0, z + 6.6, 0, 0, -90).label("idc17", 45, 5.6, 0, 0, 0.04)
    for x, y in ((-40, 30), (40, 30), (-40, 146), (40, 146)):
        k.at(DX + x, y, z + 24.6).screw(2.0, 0, 0.8)
    out.append(k.make("bits_floppy", m["inside"]))
    return out


# --- CD unit and front electronics ------------------------------------------------------------------------------

CDY = 62.0


def cd_unit(m, arts):
    """The drive behind the door: black mechanism, board over its whole back, amber flat lead through the notch."""
    b = m["blackpl"]
    x0, x1, z0, z1 = -65.6, 61.6, 75.6, 195.8
    cx = (x0 + x1) / 2
    out = [geo.box("cdbody", (x1 - x0, 20, z1 - z0), (cx, 24.4 + 10, z0), b, 0.8, 2)]
    out += [geo.box("cdrail", (5, 20, z1 - z0 - 8), (cx + q * 53, 46.2, z0 + 4), b, 0.6, 1) for q in (-1, 1)]
    out += [geo.box("cdcarrier", (113, 46, 1.6), (cx, 41, z), m["cage"], 0.3, 1) for z in (z0 - 2.2,)]
    w, h = 113, 116
    k = kit(arts, (55.0, 58.2, z0 + 2), REAR)  # board seen from the rear, lower left corner at 0
    sheet(k, w, h, "drivepcb", "gold2", [(0, 0), (w, 0), (w, h), (92, h), (92, 96), (66, 96), (66, h), (0, h)])
    for x, y, a, n in ((99, 74, 14, 20), (72, 44, 15, 20), (78, 23, 9, 10)):
        k.at(x, y).box(a, a, 2.4, "body", z=0.3, taper=0.3)
        feet(k, a, a, 2.5, n, n)
    for x, y, a, b in ((28, 103, 8, 20), (34, 70, 8, 20), (103, 47, 5, 11)):
        k.at(x, y, 0, 90).box(b, a, 2.4, "body", z=0.3, taper=0.3)
        feet(k, b, a, 2.5, 16 if b > 12 else 10, 0)
    for y in (88, 15):  # sheet clips that hold the board to the mechanism
        k.at(1.6, y).box(8, 9, 0.8, "pin", z=0.05)
        k.at(-2.6, y).box(0.8, 9, 12, "pin", z=-11.2)
    for x in (20, 99):
        k.at(x, 6).box(18, 4.6, 4.4, "din", z=0.05)
    k.at(63, 8).box(48, 8, 6.6, "sock", z=0.05)
    k.label("idc17", 45, 6, 0, 0, 6.8)
    t = kit(arts)
    t.at(cx + 8, 36, z1 + 0.06).label("l_cd", 58, 12)
    t.at(-24, 42, z1).box(25, 34, 0.5, "flex")
    t.at(-24, 59.3, z1 - 14).box(25, 0.6, 14.4, "flex")
    return [*out, k.make("bits_cdboard", m["inside"]), t.make("bits_cdtop", m["inside"])]


def cd_cable(m, arts):
    """Flat cable of the CD unit: it lies on edge, runs to the rear in a loop and ends behind the small card before the midplane."""
    k = kit(arts)
    x, z = -8.0, 85.6
    k.at(x, 67.4, z - 4).box(50, 5.0, 8, "sock2")
    k.at().ribbon([(x, 69.6, z + 1), (x, 73.4, z + 1.6), (x, 75.4, z - 3), (x, 75.4, 60)], 43, (1, 0, 0), 5)
    zm = 81.5  # from the fold on the width of the cable stands upright
    path = [
        (x - 21.5, 76.2),
        (x + 14, 76.2),
        (17, 80),
        (21, 90),
        (15, 102),
        (0, 120),
        (-9, 138),
        (-14, 150),
        (-21, 154),
        (-26, 149),
    ]
    k.at().ribbon([(p, q, zm) for p, q in [*path, (-27.4, 138), (-27.6, 126)]], 43, (0, 0, 1), 6)
    k.at(-30.0, 126, 57.5).box(5.8, 9, 48, "sock2")
    c = kit(arts, (-34.8, 162, 38), LEFT)
    sheet(c, 46, 68, "cdcard", "edge2")  # solder side to the left
    k.at().lead(
        [(22, 59, 118), (18, 76, 113), (6, 92, 108), (-8, 112, 107), (-22, 128, 106), (-31.4, 134, 101)], 1.0, "wyellow"
    )
    k.at(22, 60.6, 115.5).box(6, 4.6, 5, "wwhite")
    # loom in six colours with a black sleeve, from the drive down to the front board
    for i, n in enumerate(("wbrown", "wred", "worange", "wyellow", "wgreen", "wblue")):
        a, b = (i - 2.5) * 1.7, (i % 3 - 1) * 1.1
        k.at().lead(
            [
                (-46 + a, 62, 112),
                (-45 + a, 78, 111),
                (-43 + b, 83, 100),
                (-43 + b, 80 + i // 3, 88),
                (-44 + a, 73, 76),
                (-44 + a, 70, 66),
            ],
            0.8,
            n,
        )
    k.at().lead([(-43, 82.8, 99), (-43, 81.6, 93), (-43, 80.4, 87)], 2.7, "wblack")
    k.at(-45.6, 61, 109.5).box(12, 5, 5, "wwhite")
    k.at(-44, 70, 60.5).box(12, 5, 6, "wwhite")
    return [k.make("bits_cdcable", m["inside"]), c.make("bits_cdcard", m["inside"])]


def front_board(m, arts):
    """Amber board of the level display and the knobs, with the green board of the sockets below it."""
    k = kit(arts, (-1.9, 10.6, 52.0), FRONT)
    k.at().box(124, 32, 1.6, "amber", z=-1.6)
    k.label("amber", 124, 32, 0, 0, 0.03)
    k.quad([(62, -16, -1.63), (-62, -16, -1.63), (-62, 16, -1.63), (62, 16, -1.63)], "amber_b")
    for i in range(10):  # seven green and three red lamps
        k.at(-14 + 6.6 * i, 9.6).tube([(1.5, 0), (1.5, 3.4), (0.9, 4.2)], "ledgreen" if i < 7 else "ledred", "z", 8)
    k.at(-43.5, 9.6).box(20, 6, 4.0, "backlight", z=0.1)
    for x in (-14, 9.6, 34, 52):  # push switches under the two knobs
        k.at(x, -7.4).box(6, 6, 3.4, "wgrey", z=0.1)
        k.tube([(1.7, 3.4), (1.7, 4.6)], "sock2", "z", 8)
    k.at(32.6, 0.6).tube([(1.4, 0), (1.4, 5.6), (0.8, 6.2)], "ledgreen", "z", 8)
    k.at(50, 11, -1.6, 0, 180).box(22, 6, 7, "wwhite")
    k.at(-20, 4, -1.6, 0, 180).box(14, 6, 2, "body")
    low = kit(arts, (-1.9, 23.0, 14.0), FRONT)
    low.at().box(128, 17, 1.6, "edge", z=-1.6)
    low.at(-53.3, 0.3).box(14, 14, 14, "sock")
    for x in (-33.7, -18.1):
        low.at(x, -1).box(11, 11, 14, "sock")
    for x in (15.1, 48.7):
        low.at(x, 1).box(30, 11, 11, "sock2")
    low.at(10, 0, -1.6, 0, 180).box(48, 8, 7, "sock")
    return [k.make("bits_frontboard", m["inside"]), low.make("bits_frontports", m["inside"])]


# --- loudspeaker and battery -----------------------------------------------------------------------------------------


def speaker(m, arts):
    y, z, r = lay.SPEAKER
    k = kit(arts, (62.0, y, z), ((0, 0, 1), (1, 0, 0), (0, 1, 0)))
    r = 37.0
    back = [(9, -21.6), (19, -21.6), (19, -13), (15, -12.6), (18, -9), (r - 6, -2)]
    rim = [(r, -1.4, "rim"), (r, 0, "rim"), (r - 3, 0.42, "rim"), (r - 4.4, 1.0, "rim"), (r - 6.5, -0.2, "rim")]
    cone = [(r - 8, -0.6, "cone"), (10, -7.6, "cone"), (8.4, -8.0, "rim"), (7.4, -6.0, "conecap"), (5, -4.9, "conecap")]
    k.at().tube(
        [*back, *rim, *cone, (1, -4.6, "conecap")], "wgrey", "z", 36
    )  # one piece: a second one would close the cone
    k.at(0, 0, -21.66, 0, 180).label("l_speaker", 16, 16)
    k.at(0, -26, -9).box(16, 5, 1.2, "phenol")
    for i, c in enumerate(("worange", "wwhite")):
        k.at().lead(
            [
                (-4 + 8 * i, -26, -10),
                (-8 + 5 * i, -30, -16),
                (-14 + 3 * i, -22, -22 - i),
                (-26 + 2 * i, -12, -20),
                (-30 + 2 * i, 6, -18),
            ],
            0.75,
            c,
        )
    k.at(-29, 9, -18).box(6, 7, 5, "wwhite")
    return [k.make("bits_speaker", m["inside"])]


def battery(m, arts):
    """Round pack lying in its cup, one end to the left side, with its two leads."""
    x, y, z, r, ln = lay.BATTERY
    k = kit(arts, (x, y, z), LEFT)
    k.at().tube(
        [
            (0.1, 0),
            (r - 1, 0),
            (r, 0.8),
            (r, ln - 0.8),
            (r - 1.4, ln),
            (r - 4, ln + 0.1, "wwhite"),
            (0.1, ln + 0.2, "wwhite"),
        ],
        "battery",
        "z",
        24,
    )
    for q in (0.34, 0.67):
        k.at().tube([(r + 0.12, ln * q - 0.4), (r + 0.12, ln * q + 0.4)], "wgrey", "z", 24)
    for i, c in enumerate(("wred", "wblack")):
        a = 3 - 5 * i
        k.at().lead(
            [(a, 2, ln), (a - 1, 9, ln + 3.5), (a - 2, 19, ln + 3.5), (a - 3, 24, ln - 4), (a - 3, 23, ln - 16)], 0.7, c
        )
    k.at(-3.5, 23, 4).box(6, 7, 6, "wwhite")
    return [k.make("bits_battery", m["inside"])]


def clamp(m, arts):
    """Steel strip with two screws on the outside of the inner wall: it holds the card of the slots."""
    k = kit(arts, (66.1, 201, 219), RIGHT)
    k.at().box(12, 140, 1.0, "aludark")
    for q in (-1, 1):
        k.at(0, q * 62, 1.0).screw(3.2, 0, 0.9)
    return [k.make("bits_clamp", m["inside"])]
