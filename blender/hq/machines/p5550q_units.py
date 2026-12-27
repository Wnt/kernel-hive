"""Sheet metal inside the p5 550Q: chassis with its cages and shelves, the backplane of the media drives with its flat cables, the support
of the processor cards, the PCI dividers and the inside of the side cover. Sources and estimates: p5550q.sources.md, "Inside"."""

import geo

from machines import p5550q_front as front
from machines import p5550q_layout as lay
from machines.p5550q_boards import slab as put
from machines.p5550q_boards import world
from machines.p5550q_drives import print_x, print_y
from machines.p5550q_kit import COVER, MEDIA, REAR, SIDE, slab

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


def part_of(rects, name, w, h, real):
    """As much of a perforated print as covers w x h mm; `real` is the size it was drawn for."""
    u0, v0, u1, v1 = rects[name][0]
    return (u0, v0, u0 + (u1 - u0) * min(1, w / real[0]), v0 + (v1 - v0) * min(1, h / real[1]))


def print_z(k, z, x0, x1, y0, y1, rect):
    """Print on a sheet that looks up, its long side along y."""
    k.at().quad([(x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], rect)


def rivets(k, pts, way, r=2.4):
    """Flat rivet heads; `way` is (rx, ry) of the wall they sit on."""
    for x, y, z in pts:
        k.at(x, y, z, ry=way[1], rx=way[0]).tube([(r, 0), (r * 0.85, 0.6), (r * 0.4, 0.9)], "steel", "z", 8)


LEFT, RIGHT_, FRONT_, UP_ = (0, -90), (0, 90), (90, 0), (0, 0)


def perforate(k, side, at, a0, a1, z0, z1, tile=(60.0, 40.0)):
    """Fields of small round holes on a wall that looks along `side`, laid as whole and part tiles."""
    a = a0
    while a < a1 - 1:
        w = min(tile[0], a1 - a)
        z = z0
        while z < z1 - 1:
            h = min(tile[1], z1 - z)
            r = part_of(k.rects, "perf", w, h, tile)
            if side in "lr":
                print_x(k, at, a, a + w, z, z + h, r, -1 if side == "l" else 1)
            else:
                print_y(k, at, a, a + w, z, z + h, r, -1 if side == "f" else 1)
            z += h
        a += w


def right_wall(k, y0, y1):
    """Inner face of the wall behind the system board: stamped fields, seats of the board's screws, keyholes and rivets."""
    x = 94.0
    for y, z, w, h in ((-60, 70, 90, 60), (-60, 210, 90, 60), (-60, 350, 90, 60), (90, 120, 90, 60), (90, 290, 90, 60), (220, 90, 70, 60), (220, 230, 70, 60), (220, 370, 70, 60)):  # fmt: skip
        put(k, x - 0.8, x, y - w / 2, y + w / 2, z - h / 2, z + h / 2, "zinc", 0.0)
        put(k, x - 1.2, x - 0.8, y - w / 2 + 5, y + w / 2 - 5, z - h / 2 + 5, z + h / 2 - 5, "wall")
    for a, h in lay.PADS + lay.SCREWS:
        y, z = lay.BOARD_Y - a, lay.BOARD_Z + h
        k.at(x, y, z, ry=-90).tube([(5.4, 0), (4.4, 0.8), (1.7, 0.9), (1.7, 0.3, "void")], "steel", "z", 10)
    for i in range(6):  # slots that take the hooks of the board's carrier
        yy = lay.BOARD_Y - 40 - 84 * i
        put(k, x - 0.1, x, yy - 13, yy + 13, 27.0, 31.0, "void")
        put(k, x - 0.1, x, yy - 13, yy + 13, 449.0, 453.0, "void")
    for a0, a1, z0, z1 in ((-126, -66, 150, 230), (-126, -66, 60, 140), (150, 270, 130, 190)):
        perforate(k, "l", x - 1.3 if z0 < 150 else x - 0.05, a0, a1, z0, z1)
    rivets(k, [(x, y, z) for y in (y0 + 160, 0, 150, y1 - 8) for z in (22, 160, 310, 462)], LEFT)


def media_rear(m, arts):
    """Board behind the media drives with its plugs, and the two flat cables that hang from it in the gap before the bulkhead."""
    k = world(arts)
    y = MEDIA_END + 0.6
    put(k, -48, 38, y, y + 1.6, 290, 442, "pcbg")
    print_y(k, y + 1.65, -48, 38, 290, 442, "media", 1)
    for x, z, w, h in ((-34, 366, 10, 66), (-10, 366, 8, 52), (14, 330, 8, 40), (14, 410, 12, 26)):
        put(k, x - w / 2, x + w / 2, y + 1.6, y + 9.4, z - h / 2, z + h / 2, "black", 0.3)
    for x, z, w, h in ((28, 400, 10, 20), (26, 312, 9, 9), (-10, 312, 9, 9), (-34, 318, 7, 12)):
        put(k, x - w / 2, x + w / 2, y + 1.6, y + 3.2, z - h / 2, z + h / 2, "chip", 0.2)
    for x, z, w in ((-34, 366, 60), (-10, 366, 46)):
        put(k, x - 5, x + 5, y + 9.4, y + 14.6, z - w / 2 - 3, z + w / 2 + 3, "socket", 0.4)
    # each ribbon leaves its plug sideways, folds down and ends in a plug over the disk cage
    k.at()
    k.ribbon(
        [(-39, y + 13, 366), (-52, y + 14, 366), (-66, y + 13, 362), (-76, y + 9, 350), (-80, y + 4, 338)],
        58,
        (0, 0.1, 1),
        5,
    )
    k.ribbon(
        [(-80, y + 4, 338), (-84, y - 2, 326), (-84, y - 8, 314), (-78, y - 14, 306), (-66, y - 16, 303)],
        58,
        (0, 0.15, 1),
        5,
    )
    put(k, -68, -58, y - 21, y - 13, 272 + 4, 334, "socket", 0.4)
    put(k, -58.2, -57.4, y - 20, y - 14, 280, 330, "void")
    k.at()
    k.ribbon(
        [(-5, y + 14, 366), (8, y + 13.6, 362), (14, y + 13, 350), (16, y + 13, 330), (14, y + 13, 312)],
        44,
        (0.75, 0, 0.62),
        5,
    )
    k.at(14, y + 9, 290).box(48, 8, 12, "socket", taper=0.4)
    for i, c in enumerate(("wirered", "black", "black", "wireyellow")):  # power for the drives
        k.at()
        k.lead([(14 + 2.6 * (i - 1.5), y + 9, 410), (14 + 2.6 * (i - 1.5), y + 13, 424), (2 + 3 * i, y + 13, 440), (-20 + 3 * i, y + 13, 448), (-44, y + 13 - 2 * i, 446), (-62, y + 12 - 2 * i, 430 + 3 * i)], 1.15, c, 6, 5)  # fmt: skip
    put(k, -72, -60, y + 4, y + 14, 427, 442, "white", 0.4)
    return k.make("bits_media", m["inside"])


def shelves(k, m):
    """Sheets that part the three regions: under the supplies, and between the processor cards and the PCI cards."""
    out = []
    for z, x1, y1 in ((312.0, 40.0, REAR - 6.0), (167.0, 54.0, REAR - 6.0)):
        out.append(slab("shelf", -62.0, x1, z, z + 1.2, -40.0, y1, m["zinc"]))
        put(k, -63.2, -62.0, -40.0, y1, *((z, z + 6.0) if z > 200 else (z - 4.0, z + 1.2)), "steel")
        for i in range(4):
            print_z(k, z + 1.26, -46, 24, -24 + 82 * i, 34 + 82 * i, "perf")
        rivets(k, [(-54, -30 + 80 * i, z + 1.2) for i in range(5)], UP_)
    return out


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
    right_wall(k, y0, y1)
    # lips folded in along the open side, with the hollows for the hooks of the side cover
    put(k, -95.0, -93.8, SHEET_END, y1, 14.2, 20, "steel")
    put(k, -95.0, -93.8, SHEET_END, y1, 462, 471, "steel")
    for y, z0, z1 in ((SHEET_END, 20, 134), (SHEET_END, 284, 462), (y1 - 1.2, 176, 304)):  # not where a unit comes out
        put(k, -95.0, -86, y, y + 1.2, z0, z1, "steel")
    for i in range(5):
        yy = SHEET_END + 40 + 94 * i
        for z in (17.2, 466.5):
            print_x(k, -95.06, yy, yy + 22, z - 1.6, z + 1.6, "dark1", -1)
        rivets(k, [(-95.0, yy + 48, 17.2), (-95.0, yy + 48, 466.5)], LEFT, 2.0)
    # bulkhead: fields of holes beside the supplies' own openings, rivets, stamped ribs
    for x in (-80.0, 6.0):
        perforate(k, "b", BULK + T + 0.05, x, x + 30, 330, 450)
        perforate(k, "f", BULK - 0.05, x, x + 30, 330, 450)
    rivets(k, [(x, BULK, z) for x in (-88, -70, 36) for z in (24, 160, 306, 462)], FRONT_)
    for z in (150, 312):
        put(k, -90, 36, BULK + T, BULK + T + 1.0, z - 2, z + 2, "steel", 0.3)
    # cages: slots along their walls, rails between the disks and drives
    for i in range(8):
        zz = 26 + 31 * i
        for x, d in ((disks[0] - 0.06, -1), (disks[1] + 0.06, 1)):
            for j in range(3):
                print_x(k, x, f + 14 + 48 * j, f + 44 + 48 * j, zz, zz + 9, "dark1", d)
    for i in range(3):
        for j in range(2):
            print_x(k, tape[0] - 0.06, f + 16 + 70 * i, f + 62 + 70 * i, 300 + 72 * j, 340 + 72 * j, "dark1", -1)
    for a, b, lo, n in ((-89, -66, 292, 4), (62, 92, 22, 6)):
        for i in range(n):
            print_y(k, y0 - T - 0.05, a, b, lo + 40.0 * i, lo + 40.0 * (i + 1), part_of(k.rects, "perf", b - a, 40, (60, 40)), -1)  # fmt: skip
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
    # riveted plate with the hand hold on the fixed sheet, as on the walls of the rack model
    put(k, -97.2, -96.4, -262, -198, 300, 344, "steel")
    print_x(k, -97.26, -250, -210, 311, 333, "dark1", -1)
    rivets(k, [(-97.2, y, z) for y in (-257, -203) for z in (305, 339)], LEFT)
    perforate(k, "l", -96.46, -268, -192, 90, 190)
    # dark edge, seen through the joint beside the front cover
    put(k, -96.4, -90.5, y0 - T - 1.0, y0 - T, 14.4, 470.8, "p_void")
    return [*out, k.make("bits_chassis", m["inside"]), media_rear(m, arts)]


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
    """Trays that carry the processor cards, joined by a perforated plate at each fan (iphau750, 12), with the sheets below and above."""
    s = m["zinc"]
    y0, y1 = lay.COVER_Y[0] - 5.0, lay.COVER_Y[1] + 3.6
    out = [slab("tray", -52.0, 58.0, z, z + T, y0, y1, s) for z in (170.0, 237.6, 305.0)]
    k = world(arts)
    for y in (y0, y1 - T):
        p = slab("trayend", -52.0, 58.0, 171.4, 305, y, y + T, s)
        out.append(cutout(p, [(-46, 52, y - 9, y + 9, 177, 233), (-46, 52, y - 9, y + 9, 243, 300)], s))
        for z0 in (177, 243):  # lattice across the opening towards the fan
            for i in range(1, 7):
                put(k, -46 + 14 * i - 0.8, -46 + 14 * i + 0.8, y, y + T, z0, z0 + 56.4, "steel")
            for j in (1, 2, 3):
                put(k, -46, 52, y, y + T, z0 + 14.2 * j - 0.8, z0 + 14.2 * j + 0.8, "steel")
    for n, z in enumerate((170.0, 237.6, 305.0)):
        for y in (y0 + 20, y1 - 40):
            put(k, -54.4, -52.0, y, y + 20, z - 0.4, z + 6, "steel")
        put(k, -53.2, -52.0, y0, y1, z - 4.0, z + T, "steel")
        for i in range(5):
            print_z(k, z + T + 0.05, -36, 4, y0 + 14 + 62 * i, y0 + 70 + 62 * i, "perf")
        rivets(k, [(x, y0 + 10 + 63 * i, z + T) for x in (-44, 50) for i in range(6)], UP_, 2.0)
        if n < 2:  # black rails on which a card slides in
            for y in (y0 + 5, y1 - 12):
                put(k, -50, 56, y, y + 5, z + T, z + T + 1.4, "black", 0.3)
    out += shelves(k, m)
    return [*out, k.make("bits_support", m["inside"])]


def dividers(m, arts):
    """Four perforated sheets that lead the air between the PCI cards (iphak722): stepped outline, folded lip, two retainers each."""
    k = world(arts)
    y0, y1, x0, x1 = -20.0, REAR - 5.0, -52.0, 66.0
    out = [(x0, y0), (x1 - 26, y0), (x1 - 26, y0 + 70), (x1, y0 + 70), (x1, y1), (x0 + 14, y1), (x0 + 14, y1 - 26), (x0, y1 - 26)]  # fmt: skip
    u0, v0, u1, v1 = part_of(k.rects, "divider", y1 - y0, x1 - x0, (330, 120))
    for z in lay.SHEETS:
        k.at()
        for q, up in ((z + 1.2, True), (z, False)):
            n = k._add([(x, y, q) for x, y in out])
            uv = [(u0 + (u1 - u0) * (y - y0) / (y1 - y0), v0 + (v1 - v0) * (x - x0) / (x1 - x0)) for x, y in out]
            f = list(range(n, n + len(out)))
            k.poly(f if up else f[::-1], uv if up else uv[::-1])
        for i, (x, y) in enumerate(out):
            xx, yy = out[(i + 1) % len(out)]
            n = k._add([(x, y, z), (xx, yy, z), (xx, yy, z + 1.2), (x, y, z + 1.2)])
            k.poly([n, n + 1, n + 2, n + 3], "steel")
        put(k, x0, x0 + 1.2, y0, y1 - 26, z - 3.4, z + 1.2, "steel")
        for y in (y0 + 14, y1 - 62):
            put(k, x0 - 3, x0 + 9, y, y + 22, z + 1.2, z + 4.4, "terra", 0.4)
            put(k, x0 - 5, x0 - 3, y + 2, y + 20, z - 2.4, z + 4.4, "terra", 0.4)
            put(k, x0 + 1, x0 + 6, y + 5, y + 17, z + 4.4, z + 4.5, "p_dark")
    for i in range(5):  # guides that hold the far end of the PCI cards
        z = lay.PCB[i]
        for s0 in (-1, 1):
            if z + s0 * 4.4 < 160:
                put(k, -40, 60, -36, -24, *sorted((z + s0 * 1.6, z + s0 * 4.4)), "black", 0.3)
    put(k, -40, 60, -38, -36, 40, 158, "black")
    return [k.make("bits_dividers", m["inside"])]


def cover_inside(m, arts):
    """Service label on the inner face of the side cover, two pressed hand holds, hooks along both long edges."""
    k = world(arts)
    x = -98.8
    print_x(k, x + 0.06, -160, 180, 80, 400, "service", 1)
    for z in (28.0, 446.0):
        put(k, x, x + 2.6, -270, 290, z, z + 1.2, "steel")
        for i in range(6):
            put(k, x, x + 5.0, -250 + 100 * i, -230 + 100 * i, z - 3, z + 4, "steel", 0.4)
    for y in (-262.0, 282.0):
        put(k, x, x + 1.6, y - 1, y + 1, 30, 446, "steel")
    rivets(k, [(x, y, z) for y in (-268, 288) for z in (60, 200, 330, 430)], RIGHT_)
    return [k.make("bits_service", m["inside"])]
