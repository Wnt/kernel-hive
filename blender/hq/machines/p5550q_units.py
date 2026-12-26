"""Sheet metal and units inside the p5 550Q: chassis with its cages, card support, fans, supplies, drives, disks, panel, dividers. Sources
and estimates: p5550q.sources.md, "Inside"."""

import geo

from machines import es40_units as eu
from machines import p5550q_front as front
from machines import p5550q_layout as lay
from machines.p5550q_boards import slab as put
from machines.p5550q_boards import world
from machines.p5550q_kit import COVER, MEDIA, REAR, SIDE, X, slab

T = 1.4
WALL = 40.0  # the bulkhead ends here, so that the system board passes it
BULK = -136.0  # its place
CAGE_END = -176.0
SHEET_END = -176.0  # of the fixed sheet over the drives; the disk backplane comes out behind it
MEDIA_END = -150.0


def cutout(ob, boxes, mat):
    geo.cut(
        ob,
        [
            geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)
            for x0, x1, y0, y1, z0, z1 in boxes
        ],
        mat,
    )
    return ob


def print_x(k, x, y0, y1, z0, z1, rect, s):
    """Print on a wall that looks to the left (s -1) or the right."""
    a, b = (y1, y0) if s < 0 else (y0, y1)
    k.at().quad([(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)], rect)


def print_y(k, y, x0, x1, z0, z1, rect, s):
    """Print on a wall that looks to the front (s -1) or the rear."""
    a, b = (x0, x1) if s < 0 else (x1, x0)
    k.at().quad([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], rect)


def part_of(rects, name, w, h, real):
    """As much of a perforated print as covers w x h mm; `real` is the size it was drawn for."""
    u0, v0, u1, v1 = rects[name][0]
    return (u0, v0, u0 + (u1 - u0) * min(1, w / real[0]), v0 + (v1 - v0) * min(1, h / real[1]))


def chassis(m, arts):
    s, y0, y1 = m["zinc"], SIDE + 2.6, REAR - 1.5
    out = [
        slab("chright", 94.0, 95.4, 14, 472, y0, y1, s),
        slab("chtop", -95.0, 94.0, 471.0, 472.4, y0, y1, s),
        slab("chfloor", -95.0, 94.0, 12.8, 14.2, y0, y1, s),
    ]
    out.append(slab("chleft", -96.4, -95.0, 14.2, 471, y0, SHEET_END, s))
    plate = slab("chfront", -95.0, 94.0, 14.2, 471, y0 - T, y0, s)
    tape, disks = (-50.0, WALL), (-64.0, 56.4)
    cutout(
        plate,
        [(disks[0] + T, disks[1] - T, y0 - 9, y0 + 9, 11, 274), (tape[0] + T, tape[1] - T, y0 - 9, y0 + 9, 287, 445)],
        s,
    )
    out.append(plate)
    bulk = slab("chbulk", -95.0, WALL, 14.2, 471, BULK, BULK + T, s)
    out.append(cutout(bulk, [(-58, 34, BULK - 9, BULK + 9, 26, 136), (-58, 34, BULK - 9, BULK + 9, 184, 296)], s))
    f = MEDIA + 14.0
    for a, b, z0, z1, y in (
        (*tape, 285.6, 287.0, MEDIA_END),
        (*tape, 445.0, 446.4, MEDIA_END),
        (*disks, 274.0, 275.4, CAGE_END),
        (*disks, 141.0, 142.4, CAGE_END),
    ):
        out.append(slab("cage", a, b, z0, z1, f, y, s))
    for x, z0, z1, y in (
        (tape[0], 287, 445, MEDIA_END),
        (tape[1] - T, 287, 445, MEDIA_END),
        (disks[0], 14.4, 274, CAGE_END),
        (disks[1] - T, 14.4, 274, CAGE_END),
    ):
        out.append(slab("cage", x, x + T, z0, z1, f, y, s))
    out.append(slab("mediashelf", -4.6, -3.4, 287, 445, f, MEDIA_END, s))
    k = world(arts)
    r = k.rects
    for a, b, lo, n in ((-89, -66, 292, 4), (62, 92, 22, 6)):
        for i in range(n):
            print_y(
                k, y0 - T - 0.05, a, b, lo + 40.0 * i, lo + 40.0 * (i + 1), part_of(r, "perf", b - a, 40, (60, 40)), -1
            )
    for z in (23.0, 42.0):  # the brown-red plugs behind the foot of the right grille stand on pegs
        put(k, 74, 83, COVER + 8.0, y0 - T, z + 2, z + 11, "p_dark")
    for z0 in (150, 192, 234, 340, 382):  # vents of the right wall, beside the fans and the supplies
        print_x(k, 95.45, -124, -64, z0, z0 + 42, "perf", 1)
    for z in range(4):  # rails between the disks
        for x in (disks[0] + T, disks[1] - T - 3):
            put(k, x, x + 3, f + 2, CAGE_END - 4, front.disk_z(z) + 15.6, front.disk_z(z) + 17.0, "zincdark")
    for y in (-280.0, -230.0, -190.0):
        for z in (40.0, 240.0, 455.0):
            k.at(-96.45, y, z, ry=-90).screw(2.8, 0, 1.4)
    put(
        k, -96.4, -90.5, y0 - T - 1.0, y0 - T, 14.4, 470.8, "p_void"
    )  # dark edge, seen through the joint beside the front cover
    # studs of the system board
    b = lay.boards()["p5sys"]
    for a, h, _r in b.holes:
        k.at(lay.BOARD_X + 1.7, lay.BOARD_Y - a, lay.BOARD_Z + h, ry=90).tube(
            [(3.0, 0), (3.0, 94.0 - lay.BOARD_X - 1.7)], "tin", "z", 8
        )
    return [*out, k.make("bits_chassis", m["inside"])]


def rear_wall(obs):
    """Openings of the rear sheet that the closed machine hides: the supplies and the graphics card come out to the left, so their
    windows run on below the flange of the side cover and behind the grille beside the slots."""
    from machines.p5550q_rear import CARD, SLOTS, SUPPLY

    z = SLOTS[CARD]
    for o in obs:
        if o.name.startswith("rearsheet"):
            cutout(
                o,
                [(-110, a + 4, REAR - 9, REAR + 9, c - 0.8, d + 0.8) for a, _b, c, d in SUPPLY]
                + [(-40, 0, REAR - 9, REAR + 9, z - 6.6, z + 6.6)],
                None,
            )
    return obs


def support(m, arts):
    """Trays that carry the processor cards, joined by a perforated plate at each fan (iphau750, 12)."""
    s = m["zinc"]
    y0, y1 = lay.COVER_Y[0] - 5.0, lay.COVER_Y[1] + 3.6
    out = [slab("tray", -52.0, 58.0, z, z + T, y0, y1, s) for z in (170.0, 237.6, 305.0)]
    k = world(arts)
    for y in (y0, y1 - T):
        p = slab("trayend", -52.0, 58.0, 171.4, 305, y, y + T, s)
        out.append(cutout(p, [(-46, 52, y - 9, y + 9, 177, 233), (-46, 52, y - 9, y + 9, 243, 300)], s))
    for z in (170.0, 237.6, 305.0):
        for y in (y0 + 20, y1 - 40):
            put(k, -54.4, -52.0, y, y + 20, z - 0.4, z + 6, "steel")
    return [*out, k.make("bits_support", m["inside"])]


def fan(m, arts, name):
    """Fan in its black carrier; the terracotta latch at the left says that it may be changed while the machine runs."""
    y, z = lay.FANS[name]
    k, a = world(arts), lay.FAN / 2
    eu.fan(k, 0, y, z, lay.FAN, 34)
    for q in (-1, 1):
        put(k, -a - 1.5, a + 1.5, y - 18, y + 18, z + q * (a + 0.9) - 0.7, z + q * (a + 0.9) + 0.7, "black")
    put(k, a + 0.2, a + 1.6, y - 18, y + 18, z - a - 0.2, z + a + 0.2, "black")
    put(k, -a - 1.8, -a - 0.2, y - 18, y + 18, z - a - 1.6, z + a + 1.6, "black")
    for q in (-1, 1):
        w = z + q * 38
        put(k, -a - 8.0, -a - 1.8, y - 11, y + 11, w - 15, w + 15, "terra", 0.8)
        put(k, -a - 8.3, -a - 8.0, y - 6, y + 6, w - 8, w + 8, "void")
    put(k, -a - 2.4, -a - 1.8, y - 3, y + 3, z - 3, z + 3, "amberlamp")
    put(k, a + 1.6, a + 8.0, y - 7, y + 7, z - 40, z - 22, "black")  # its plug towards the system board
    return [k.make(f"bits_fan_{name}", m["inside"])]


def supply(m, arts, i):
    """Zinc body of supply i behind the face that the closed model shows (photographs of FC 7889)."""
    from machines.p5550q_rear import SUPPLY

    x0, x1, z0, z1 = SUPPLY[i]
    y0, y1 = lay.SUPPLY_Y
    k = world(arts)
    put(k, x0, x1, y0, y1, z0, z1, "steel")
    print_y(k, y0 - 0.06, x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6, "grille", -1)
    mid = (z0 + z1) / 2
    ya = (y0 + y1) / 2 + 6
    print_x(k, x0 - 0.06, ya - 76, ya + 76, mid - 23, mid + 17, "psulabel", -1)
    for a, s in ((y0 + 2, 1), (y1 - 4, -1)):
        put(k, x0 - 4.0, x0, *sorted((a + s * 12, a + s * 44)), mid - 21, mid + 14, "steel", 0.4)
        put(k, x0 - 8.0, x0 - 4.0, *sorted((a, a + s * 72)), mid - 17, mid + 9, "terra", 0.8)
        put(k, x0 - 8.5, x0 - 8.0, *sorted((a + s * 24, a + s * 46)), mid - 10, mid + 3, "p_dark")
    for j, c in enumerate(("greenlamp", "greenlamp", "amberlamp")):
        put(k, x0 - 0.8, x0, y0 + 24 + 6 * j, y0 + 27 + 6 * j, z1 - 9, z1 - 6, c)
    y = lay.BOARD_Y - (592 + 57) * lay.K
    h = lay.boards()["p5sys"].mm(0, lay.SUPPLY_PLUGS[i])[1] + lay.BOARD_Z
    put(k, x1, lay.BOARD_X - 27.2, y - 47, y + 47, h - 8, h + 8, "black", 0.3)
    for q in range(3):
        k.at(x0 + 18 + 30 * q, y1 - 40, z1).screw(2.4, 0, 0.8)
        k.at(x0 + 18 + 30 * q, y0 + 40, z1).screw(2.4, 0, 0.8)
    return [k.make(f"bits_psu{i}", m["inside"])]


def dividers(m, arts):
    """Four perforated sheets that lead the air between the PCI cards (iphak722)."""
    k = world(arts)
    y0, y1, x0, x1 = -34.0, REAR - 5.0, -52.0, 66.0
    r = part_of(k.rects, "divider", y1 - y0, x1 - x0, (330, 100))
    for z in lay.SHEETS:
        put(k, x0, x1, y0, y1, z, z + 1.2, "zinc")
        for q, up in ((z + 1.26, 1), (z - 0.06, -1)):
            pts = [(x0 + 6, y1, q), (x0 + 6, y0, q), (x1 - 2, y0, q), (x1 - 2, y1, q)]
            k.at().quad(pts if up > 0 else pts[::-1], r)
        for y in (y0 + 14, y1 - 34):
            put(k, x0 - 3, x0 + 8, y, y + 20, z - 1.4, z + 5.0, "terra", 0.4)
    return [k.make("bits_dividers", m["inside"])]


def disk(m, arts, i):
    """The Ultra320 disk in its carrier."""
    z, y0, y1 = front.disk_z(i), MEDIA + 8.0, -180.0
    k = world(arts)
    put(k, -54.8, 46.8, y0, y1, z - 12.6, z + 12.2, "drivemetal", 0.3)
    k.at(-4.0, (y0 + y1) / 2, z + 12.24).label("disktop", 98, 144)
    k.at(-4.0, (y0 + y1) / 2 + 4, z - 14.0).box(90, 118, 1.4, "pcbg", floor=True)
    for x in (-59.6, 48.6):
        put(k, x, x + 1.6 + 2.0, y0, y1 - 14, z - 12.6, z + 8, "p_black")
    put(k, -36, 28, y1, y1 + 2.0, z - 9, z - 3, "black")
    return [k.make(f"bits_disk{i}", m["inside"])]


def filler_back(m, arts):
    k = world(arts)
    put(k, -58, 50, MEDIA + 12, MEDIA + 60, 20, 22, "p_black")
    put(k, -58, 50, MEDIA + 12, MEDIA + 60, 132, 134, "p_black")
    return [k.make("bits_filler", m["inside"])]


def drive(m, arts, name, x0, x1, z0, z1, y0, y1):
    """Metal body of a drive standing on its edge, its lid to the left."""
    k = world(arts)
    put(k, x0, x1, y0, y1, z0, z1, "drivemetal", 0.3)
    ym, zm = (y0 + y1) / 2, (z0 + z1) / 2
    put(k, x0 - 0.4, x0, ym - 50, ym + 30, zm - 44, zm + 34, "label")
    put(k, x0 - 0.5, x0 - 0.4, ym - 40, ym + 10, zm + 4, zm + 9, "p_dark")
    put(k, x0 - 0.5, x0 - 0.4, ym - 30, ym + 10, zm - 14, zm - 11, "p_dark")
    put(k, x0 + 2, x1 - 2, y1, y1 + 3.0, z0 + 14, z0 + 84, "black")
    for y in (y0 + 24, y1 - 24):
        k.at(x0, y, z0 + 10, ry=-90).screw(2.2, 0, 0.6)
        k.at(x0, y, z1 - 10, ry=-90).screw(2.2, 0, 0.6)
    return [k.make(f"bits_{name}", m["inside"])]


def tape(m, arts):
    return drive(m, arts, "tape", X(54.0), X(95.0), 292.0, 441.0, COVER + 21.0, -152.0)


def dvd(m, arts):
    return drive(m, arts, "dvd", X(104.8), X(117.5), 298.0, 427.0, COVER + 6.4, -206.0)


def slim(m, arts):
    k = world(arts)
    put(k, X(123), X(137), COVER + 10, COVER + 40, 300, 404, "p_bay")
    return [k.make("bits_slim", m["inside"])]


def panel_back(m, arts):
    """The panel's housing with its board and the plug of its cable."""
    x0, x1, z0, z1 = front.PANEL
    y = COVER + 16.0
    k = world(arts)
    put(k, x0 + 2, x1 - 2, y, y + 14, z0 + 2, z1 - 2, "p_black")
    put(k, x0 + 5, x1 - 5, y + 14, y + 15.6, z0 + 4, z1 - 4, "pcbg")
    put(k, -26, 14, y + 15.6, y + 23, 484, 491, "black")
    for x in (-34, 24, 34):
        put(k, x, x + 8, y + 15.6, y + 17.4, 496, 503, "chip")
    return [k.make("bits_panel", m["inside"])]


def cover_inside(m, arts):
    """Service label on the inner face of the side cover."""
    k = world(arts)
    print_x(k, -98.75, -140, 160, 150, 350, "service", 1)
    return [k.make("bits_service", m["inside"])]
