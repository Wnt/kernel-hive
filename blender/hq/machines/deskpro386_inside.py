"""Sheet metal, drive, power supply, fan, loudspeaker and cables inside the Compaq Deskpro 386s/20, in the unit frame of deskpro386_unit.py.
Sizes come from photos M/10 and M/12, whose cameras were solved from the system board: deskpro386.sources.md, "Inside".
"""

import math

import geo

from machines import deskpro386_layout as lay
from machines.deskpro386_boards import BZ, X0, Y0, Kit

FAN = (51.0, 88.5)
PSU = (122.5, 185.0, 24.7, 362.0, 24.0, 136.5)
CAGE = (-46.0, 113.0, 26.0, 330.0, 31.0)  # left, right, front, rear, floor
VENTS = [-157.0 + 17.6 * i for i in range(6)] + [-60.0 + 5.9 * i for i in range(28)]


def capsule(x, y, w, h, n=5):
    """Outline of a slot with round ends, w along the first axis."""
    r = min(w, h) / 2
    pts = []
    for q in range(4):
        cx, cy = (w / 2 - r) * (1 if q in (0, 3) else -1), (h / 2 - r) * (1 if q < 2 else -1)
        pts += [
            (x + cx + r * math.cos(math.pi / 2 * (q + i / n)), y + cy + r * math.sin(math.pi / 2 * (q + i / n)))
            for i in range(n + 1)
        ]
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) > 0.01:
            out.append(p)
    return out[:-1] if math.dist(out[0], out[-1]) < 0.01 else out


def slot(axis, a, b, w, h, lo, hi):
    return geo.prism("s", capsule(a, b, w, h), axis, lo, hi, None)


def torx(k, x, y, z, **turn):
    k.at(x, y, z, **turn).tube(
        [(4.2, 0), (4.2, 0.6), (3.6, 0.7), (3.4, 2.2), (2.6, 2.8), (1.4, 2.8, "shadow")], "steel", "z", 14
    )


def vent(pan, m):
    """Row of slots in the floor just ahead of the board, cut in the closed model's pan."""
    geo.cut(pan, [slot("z", x, 28.6, 2.4, 6.4, 6, 12) for x in VENTS], m["sheet"])


def chassis(m, arts):
    z = m["sheet"]
    left = geo.box("wall", (1.0, 343, 121), (-186.6, 194, 23), z, 0)
    right = geo.box("wall", (1.0, 343, 121), (186.6, 194, 23), z, 0)
    geo.cut(left, [slot("x", y, h, 4.4, 9, -190, -183) for y, h in ((131, 54), (118, 54), (118, 80), (100, 104))], z)
    front = geo.box("frontsheet", (133, 1.0, 123), (-119.6, 23.4, 22.4), z, 0)
    geo.cut(front, [slot("y", -182 + 9.6 * i, h, 4.6, 3.6, 20, 27) for h in (66, 140) for i in range(13)], z)
    back = geo.box("backsheet", (373, 0.8, 112), (0, 367.4, 34.4), z, 0)  # metal lining of the rear panel
    holes = [slot("y", -12, 121.5, 26, 26, 364, 371), slot("y", -38, 72, 3.4, 36, 364, 371)]
    holes += [
        geo.box("s", size, at, None, 0)
        for size, at in (
            ((88.6, 8, 90), (-118.3, 367, 25)),
            ((96, 8, 92), (51, 367, 42.6)),
            ((30, 8, 22), (165, 367, 26.5)),
        )
    ]
    geo.cut(back, holes, z)
    out = [left, right, front, back]
    k = Kit(arts)
    for y, h, n in (
        (290, 128, 60),
        (290, 112, 60),
        (290, 96, 60),
        (290, 80, 60),
        (215, 122, 44),
        (215, 38, 60),
    ):  # pressed ribs
        k.at(-186.1, y, h).box(1.0, n, 2.6, "zinc", floor=True, taper=0.3)
    k.at(-46, 360.2, 44).tube([(4.4, -26), (4.4, 26)], "steel", "x", 14)  # bright rail over the ports
    k.at().quad([(-186.05, 153, 58), (-186.05, 215, 58), (-186.05, 215, 102), (-186.05, 153, 102)], "yellow")
    k.at(154, 60, 9.6).box(58, 14, 14.2, "zinc")  # shelves under the power supply
    k.at(154, 330, 9.6).box(58, 14, 14.2, "zinc")
    for a, h in lay.SCREWED + lay.RINGS:
        k.at(X0 + a, Y0 + h, 9.6).tube([(3.6, 0), (3.6, BZ - 11.3)], "zincdark", "z", 6)
    guide(k)
    latch(k)
    return [*out, k.make("bits_case", m["inside"])]


def guide(k):
    """Black guide for the front ends of long cards: five grooves, one in line with each slot."""
    k.at(-113, 25.1, 72).box(104, 2.4, 60, "guide", floor=True)
    for a in (*lay.ISA_A, lay.SHORT[0] + 0.2):
        for s in (-1.8, 1.8):
            k.at(X0 + a + s, 28.1, 92).box(
                1.6, 4, 42, "guide", floor=True
            )  # ESTIMATE: the board's front edge passes behind
    for x in (-143.4, -123.2, -102.8, -82.6):
        k.at(x, 27.0, 98).box(16, 2.0, 2.4, "guide", floor=True)


def latch(k):
    """Barrel of the lock with its bent bolt, which holds the cover."""
    k.at(-12, 0, 121.5).tube([(9.4, 344), (9.4, 368)], "steel", "y", 20)
    k.at(-12, 0, 121.5).tube([(12.6, 362.6), (12.6, 366.6)], "steel", "y", 6)
    k.at(-12, 0, 121.5).tube([(5.6, 338.6), (6.2, 339.2), (6.2, 342)], "zincdark", "y", 12)
    k.at(-24, 343, 118).box(34, 1.8, 9, "steel", floor=True)
    k.at(-40.2, 351, 118).box(1.8, 17.8, 9, "steel", floor=True)


def label_plate(m, arts):
    """Plate over the diskette drive with the drawing of the board."""
    k = Kit(arts)
    k.at(38.5, 91, 138.4).box(187, 130, 0.9, "zinc", floor=True)
    k.at(38.5, 91, 138.4).label("syslabel", 170, 116, x=0, y=2, z=0.95)
    for y in (26.4, 155.6):
        k.at(36, y, 132.4).box(156, 0.9, 6.0, "zinc", floor=True)
    for x in (-50.4, 128.0):
        torx(k, x, 91, 139.3)
    return [k.make("bits_plate", m["inside"])]


def disk_bracket(m, arts):
    """Slotted shelf at the rear of the cage where a hard disk would hang."""
    z = m["sheet"]
    top = geo.box("shelf", (130, 104, 1.0), (12, 279, 129.4), z, 0)
    geo.cut(top, [slot("z", x, y, 25, 3.4, 125, 134) for x in (-12, 20, 52) for y in (246, 267.5, 288, 308)], z)
    k = Kit(arts)
    for y, h in ((227.4, 9), (330.6, 9)):
        k.at(12, y, 129.4 - h).box(116, 0.9, h, "zinc", floor=True)
    k.at(76.4, 279, 121).box(0.9, 88, 8.6, "zinc", floor=True)
    torx(k, -49.6, 280, 130.4)
    return [top, k.make("bits_shelf", m["inside"])]


def cage(m, arts):
    x0, x1, y0, y1, z0 = CAGE
    z, out = m["sheet"], []
    wall = [(y0, z0), (y1, z0), (y1, 129.2), (226, 129.2), (226, 110), (160, 110), (160, 138.2), (y0, 138.2)]
    tail = [(y0, z0), (y1, z0), (y1, 52), (364, 52), (364, 138.2), (y1 + 1.4, 138.2), (y1 + 1.4, 129.2), *wall[3:]]
    for x in (x0, x1):  # the left wall runs on to the rear panel, beside the lock
        w = geo.prism("cagewall", tail if x < 0 else wall, "x", x - 0.5, x + 0.5, z)
        holes = [slot("x", y, h, 34, 4.6, x - 4, x + 4) for y in (54, 100) for h in (48, 60, 72, 84)] + [
            slot("x", y, 120, 5, 5, x - 4, x + 4) for y in (40, 90, 146, 250, 316)
        ]
        geo.cut(w, holes, z)
        if x == x1:  # ESTIMATE: the lower rear corner is cut away for the supply's lead to the board
            corner = [(262, z0 - 5), (y1 + 5, z0 - 5), (y1 + 5, 96), (262, 96)]
            geo.cut(w, [geo.prism("c", corner, "x", x - 4, x + 4, None)], z)
        out.append(w)
    k = Kit(arts)
    # ESTIMATE: the floor stops short of the right wall, the board's cables and their plugs come up between the two
    k.at((x0 + x1 - 12) / 2, (y0 + y1) / 2, z0).box(x1 - x0 - 12.6, y1 - y0, 1.0, "dull", floor=True)
    k.at((x0 + x1 - 17) / 2, 226.6, z0 + 1).box(x1 - x0 - 17.6, 1.0, 30, "zinc", floor=True)
    for x, s in ((x0, -1), (x1, 1)):  # turned edges that carry the shelf and the plate
        k.at(x + s * 3.6, 278, 128.4).box(7.4, 103, 0.9, "zinc", floor=True)
        k.at(x + s * 3.0, 93, 137.4).box(6.2, 134, 0.9, "zinc", floor=True)
    for y in (44, 140):  # rails for the two lower bays
        for z1 in (77.8, 106.4):
            for x, wide in ((x0 + 4, 6.6), (x1 - 8.0, 4.0)):  # the right one is narrow, the cables pass outside it
                k.at(x, y + 20, z1).box(wide, 60, 0.9, "zinc", floor=True)
    return [*out, k.make("bits_cage", m["inside"])]


def drive(m, arts):
    """Body of the 3.5-inch drive on its tray, behind the front of the closed model."""
    k = Kit(arts)
    tray = [(-42, 15), (97, 15), (97, 150), (86, 168), (-28, 168), (-42, 150)]  # short of the board's cable plugs
    n = k._add([(x, y, 108.0) for x, y in tray] + [(x, y, 109.0) for x, y in tray])
    k.poly([n + 6 + i for i in range(6)], "fdsteel")
    k.poly([n + i for i in reversed(range(6))], "fdsteel")
    for i in range(6):
        j = (i + 1) % 6
        k.poly([n + i, n + j, n + 6 + j, n + 6 + i], "fdsteel")
    for x in (-41.6, 96.6):
        k.at(x, 87, 109).box(0.9, 124, 12, "fdsteel")
    x = 34.9
    k.at(x, 90, 110.2).box(101.6, 145, 22.6, "fdsteel", floor=True)
    k.at(x, 40, 132.8).box(92, 34, 0.7, "fdblack")
    k.at(x, 104, 132.8).box(96, 84, 0.8, "zinc", taper=0.5)
    for s in (-1, 1):
        torx(k, x + s * 44, 28, 132.8)
        torx(k, x + s * 44, 154, 132.8)
    k.at(x - 14, 163.6, 112).box(46, 5.6, 8.4, "wblack", floor=True)
    k.at(x + 36, 164, 112).box(13, 6, 8.4, "nylon", floor=True)
    for i in range(4):
        k.at(x + 36 + (i - 1.5) * 2.5, 167.05, 114).box(1.2, 0.1, 3.2, "shadow", floor=True)
    return [k.make("bits_drive", m["inside"])]


def blanks(m, arts):
    """Tabs behind the two plastic fronts."""
    k = Kit(arts)
    for z in (52, 90):
        for x in (-31, 105):
            k.at(x, 20, z).box(1.2, 10, 12, "fdblack", floor=True)
    return [k.make("bits_blank", m["inside"])]


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = PSU
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(arts)
    k.at(cx, cy, z0).box(x1 - x0, y1 - y0, z1 - z0, "zinc", floor=True)
    k.at(x0 + 14.5, 180, z1).label("round", 24, 300, z=0.06)
    k.at(x0 + 39.5, 180, z1).label("slots", 23, 300, z=0.06)
    k.at(x0 + 53.6, cy, z1).box(1.0, y1 - y0 - 2, 0.7, "zincdark")
    k.at().quad([(x0 - 0.06, 141, 32), (x0 - 0.06, 141, 124), (x0 - 0.06, 211, 124), (x0 - 0.06, 211, 32)], "psulabel")
    for y in (60, 120, 260, 330):  # folded seam with its screws
        torx(k, x0, y, 130, ry=-90)
    k.at(x0 - 1.6, 292, 62).box(3.2, 66, 22, "wblack", floor=True)  # grommet where the wires leave
    return [k.make("bits_supply", m["inside"])]


def fan(m, arts):
    fx, fz = FAN
    k = Kit(arts)
    k.at(fx, 342.6, fz, rx=90).fan(87, 9.6, 41.2, 18, 7, 1)
    k.at(fx, 355.8, fz + 43.4).box(88, 26, 1.6, "fan", floor=True)
    for s in (-1, 1):
        k.at(fx + s * 43.6, 355.8, fz - 43).box(1.2, 26, 87, "fan", floor=True)
    for r in (41.6, 30, 18):  # wire guard on the side towards the drives
        k.at(fx, 331.2, fz, rx=90).loop(r, 0.9, "blade")
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k.at().wire([(fx + r * math.cos(a), 331.2, fz + r * math.sin(a)) for r in (6, 24, 44)], 0.9, "blade", 5)
    x, y = X0 + lay.FAN_PLUG[0], Y0 + lay.FAN_PLUG[1]
    k.at(x, y - 0.6, BZ + 3.8).box(10.4, 5.0, 8.6, "nylon", floor=True)
    for i, c in enumerate(("wred", "yellow", "wblack")):
        q = x + (i - 1) * 2.5
        k.at().lead(
            [(q, y - 0.4, BZ + 11), (q, y + 0.2, BZ + 17), (q - 1, y + 2.0, BZ + 23), (fx + (i - 1) * 2.4, 336, 52)],
            0.75,
            c,
            5,
            5,
        )
    return [k.make("bits_fan", m["inside"])]


def speaker(m, arts):
    k = Kit(arts)
    y, z = 57.0, 52.0
    k.at(0, y, z).tube(
        [(27, -185.8), (27, -183.2), (24.6, -182.6), (20, -176), (14.4, -169), (14.4, -167.4)], "speaker", "x", 28
    )
    k.at(0, y, z).tube([(13.4, -167.4), (14.2, -166.6), (14.2, -156.4), (13.4, -155.6)], "magnet", "x", 22)
    for s in (-1, 1):  # wire clip
        k.at().wire(
            [
                (-186, y + s * 20, z + 24),
                (-176, y + s * 17, z + 21),
                (-168, y + s * 15.4, z + 8),
                (-168, y + s * 15.4, z - 8),
                (-176, y + s * 17, z - 21),
                (-186, y + s * 20, z - 24),
            ],
            0.8,
            "steel",
            5,
        )
    px, py = X0 + lay.SPEAKER_PLUG[0], Y0 + lay.SPEAKER_PLUG[1]
    k.at(px, py, BZ + 0.6).box(13.4, 10.2, 5.4, "maroon", floor=True, taper=0.2)
    for i, s in enumerate((-1, 1)):
        k.at().lead(
            [
                (px - 6, py + s * 3.6, BZ + 3),
                (px - 12, py + s * 4, BZ + 6),
                (px - 17, py + 6 + s * 3, 34),
                (-168, y - 9 + s * 3, 40),
                (-175, y - 14 + s * 4, 46 + 2 * i),
            ],
            0.85,
            "wblack",
            6,
            6,
        )
    return [k.make("bits_speaker", m["inside"])]


# --- cables ---------------------------------------------------------------------------------


def plug(k, h, n, strain=True):
    """Ribbon plug on one of the pin headers at the right-hand edge of the board."""
    x, y = X0 + 262.2, Y0 + h
    k.at(x, y, BZ + 0.1).box(5.2, n * 2.54 + 5, 6.6, "wblack", floor=True)
    if strain:
        k.at(x + 3.2, y, BZ + 1.0).box(1.4, n * 2.54 + 3, 4.8, "wblack", floor=True)
    return x + 4.4, y, BZ + 3.4


ALONG = (0, 1, 0)


def ribbon_diskette(m, arts):
    k = Kit(arts)
    h, n = lay.HEADERS[1]
    x, y, z = plug(k, h, n)
    w = n * 2 * 1.27
    k.at().flat(
        [
            (x, y, z),
            (111, y, z + 0.6),
            (111.9, y, 30),
            (111.9, y + 6, 58),
            (111.9, y + 40, 100),
            (108, y + 48, 122),
            (100, y + 50, 128),
            (70, y + 52, 125),
            (36, y + 53, 114),
            (20, y + 53, 111),
        ],
        w,
        ALONG,
        "ribbon34",
    )
    k.at(14, y + 53, 104, 90).box(53, 13, 13, "cardblue", floor=True)
    k.box(46, 0.1, 3.0, "hole", y=-6.55, z=5, floor=True)
    for i in range(17):
        k.box(1.0, 9, 0.5, "bluedark", x=(i - 8) * 2.9, z=13.0)
    vec, r = geo.Vector, (y + 53, 1.0)  # from the free plug on to the drive, the ribbon turning a quarter
    way = [
        (7.4, r[0], 111),
        (-8, r[0] - 1, 107),
        (-14, r[0] - 5, 96),
        (-4, 187, 89),
        (12, 180, 93),
        (20.9, 173.6, 107),
        (20.9, 170.8, 116),
    ]
    turn = [(0, 1, 0), (0, 1, 0), (0.3, 1, 0), (0.75, 0.7, 0), (1, 0.2, 0), (1, 0, 0), (1, 0, 0)]
    k.at().twist([vec(q) for q in way], [vec(q) for q in turn], w, "ribbon34", 5)
    k.at(20.9, 169.2, 111.6).box(47, 4.6, 9.2, "wblack", floor=True)
    return [k.make("bits_ribbon", m["inside"])]


def ribbon_disk(m, arts):
    k = Kit(arts)
    h, n = lay.HEADERS[0]
    x, y, z = plug(k, h, n)
    w = n * 2 * 1.27
    k.at().flat(
        [
            (x, y, z),
            (111, y, z + 0.6),
            (110.8, y, 30),
            (110.8, y, 58),
            (110.8, y - 3, 100),
            (108, y - 5, 114.4),
            (100, y - 6, 117),
            (84, y - 7, 108),
            (72, y - 7, 86),
            (58, y - 7, 62),
            (36, y - 7, 52),
        ],
        w,
        ALONG,
        "ribbon40",
    )
    k.at(32, y - 7, 44).box(9, w + 4, 8.6, "wblack", floor=True)
    return [k.make("bits_ribbon", m["inside"])]


def ribbon_third(m, arts):
    k = Kit(arts)
    h, n = lay.HEADERS[2]
    x, y, z = plug(k, h, n)
    w = n * 2 * 1.27
    k.at().flat(
        [
            (x, y, z),
            (111, y, z + 0.6),
            (110.5, y, 30),
            (110.5, y, 58),
            (110.5, y + 6, 92),
            (110.5, y + 40, 112),
            (110.5, y + 92, 121),
        ],
        w,
        (0, 0.96, 0.28),
        "ribbon28",
        6,
    )
    return [k.make("bits_ribbon", m["inside"])]


def lead_main(m, arts):
    """The supply's lead to the board: one plug in line with 15 contacts, white wires."""
    k = Kit(arts)
    (a, h), n = lay.POWER, lay.POWER_N
    x, y = X0 + a + 11.4, Y0 + h
    k.at(x, y, BZ + 1.6).box(15.6, n * 3.96 + 1.6, 9.4, "cream", floor=True, top="powertop")
    for i in range(n):
        q = y + (i - (n - 1) / 2) * 3.96
        t = 270 + i * 3.0 + (i % 3) * 1.6
        k.at().lead(
            [
                (x + 7.4, q, BZ + 6),
                (x + 12.4, q, BZ + 7),
                (x + 15.8, (q * 2 + t) / 3, 44 + (i % 4) * 2),
                (116.8, t, 66 + (i % 3) * 5),  # ends against the face of the supply
            ],
            1.15,
            "wcream",
            5,
            4,
        )
    return [k.make("bits_mainlead", m["inside"])]


def leads_drive(m, arts):
    """Two leads from the board's own drive sockets to plugs that hang free."""
    k = Kit(arts)
    x = X0 + 264.2
    ways = (
        (
            lay.DRIVE_POWER[1],
            [(107, 0, 24.4), (109.2, 6, 30), (109.2, 26, 76), (109.2, 40, 118), (106, 54, 142), (95, 58, 141)],
            (78, 326, 134.4),
            200,
        ),
        (
            lay.DRIVE_POWER[2],
            [
                (107, 0, 24.4),
                (109.2, -2, 30),
                (109.2, -12, 80),
                (109.2, -28, 114),
                (104, -31, 122.6),
                (74, -36, 112),
                (24, -46, 90),
            ],
            (-2, 214, 76),
            172,
        ),
    )
    for h, way, end, deg in ways:
        y = Y0 + h
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        for i, col in enumerate(("wwhite", "wblack", "wblack", "wviolet")):
            o = (i - 1.5) * 2.0
            e = (end[0] - 11 * c - o * 1.6 * s, end[1] - 11 * s + o * 1.6 * c, end[2])
            pts = [(x - 0.4, y + o * 0.86, BZ + 5.4)] + [
                (p[0] + (0.6 * o if j > 3 else 0), y + p[1] + o, p[2] - (0 if j < 3 else 0.5 * abs(o)))
                for j, p in enumerate(way)
            ]
            k.at().lead([*pts, e], 1.0, col, 5, 5)
        k.at(*end, deg).box(23, 21, 6.4, "nylon", z=-3.2, floor=True)
        k.box(0.1, 18, 4.0, "shadow", x=11.55, z=-2, floor=True)
        for i in range(4):
            k.box(0.2, 3.0, 3.0, "nylon", x=11.6, y=(i - 1.5) * 5, z=-1.5, floor=True)
    return [k.make("bits_leads", m["inside"])]
