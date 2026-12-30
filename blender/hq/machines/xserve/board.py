"""Circuit boards inside the Xserve, from the places in layout.py: logic board, processors, memory, risers, graphics card,
drive backplane, power board and front panel board. y of every kit is d, the millimetres behind the front of the bezel."""

import math

from machines.gateway import boards as gateway_boards
from machines.xserve import layout as lay
from machines.dc5800.units import bx, pic
from machines.xserve.kit import F

sheet = gateway_boards.sheet


def kit(arts, z=0.0):
    return gateway_boards.Kit({"gwin": arts["xt"]}, ((0, F, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1))))


def knob(k, x, d, h=15.0):
    """Black captive thumbscrew on its silver sleeve."""
    k.at(x, d).tube(
        [
            (3.6, 0.1),
            (3.6, h - 9, "sock"),
            (6.2, h - 8.6, "sock"),
            (6.2, h - 0.8, "sock"),
            (5.2, h, "sock"),
            (3.0, h, "silver"),
            (3.0, h + 0.3, "silver"),
        ],
        "steel",
        "z",
        14,
    )
    k.at(x, d, h + 0.32).box(3.6, 0.8, 0.05, "dark")
    k.box(0.8, 3.6, 0.05, "dark")


def spring(k, box, top):
    """Wire that holds a cooler down: across its middle, then along both sides to a hook."""
    x0, d0, x1, d1 = box
    m = (x0 + x1) / 2
    w = (x1 - x0) * 0.42
    k.at().wire(
        [
            (m - w, d0 - 4, 0.4),
            (m - w, d0 - 4, top * 0.6),
            (m, d0 - 4, top - 1),
            (m, d0, top + 0.6),
            (m, d1, top + 0.6),
            (m, d1 + 4, top - 1),
            (m + w, d1 + 4, top * 0.6),
            (m + w, d1 + 4, 0.4),
        ],
        0.8,
        "silver",
        5,
    )
    for x, d in ((m - w, d0 - 4), (m + w, d1 + 4)):
        k.at(x, d).box(6, 2.4, 2.2, "sock", z=0.05)


def fins(k, box, z0, z1, n, col, t=0.8):
    """Plates that run along the air stream."""
    x0, d0, x1, d1 = box
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        k.at(x, (d0 + d1) / 2, z0).box(t, d1 - d0, z1 - z0, col)


def socket(k, x, d):
    """LGA771: tan body with its contacts, steel frame, load plate and lever."""
    k.at(x, d).box(43, 43, 3.6, "sock", z=0.1)
    k.label("lga", 38.4, 38.4, z=3.74)
    for a, b, w, h in ((-21.4, 0, 4.2, 56), (21.4, 0, 4.2, 56), (0, -24.0, 38.6, 8.4), (0, 24.0, 38.6, 8.4)):
        k.at(x + a, d + b).box(w, h, 5.0, "frame", z=0.12, taper=0.3)
    k.at().wire(
        [
            (x - 26, d - 26, 3.2),
            (x - 26, d + 22, 3.2),
            (x - 26, d + 33, 4.4),
            (x - 20, d + 35, 4.6),
            (x - 18, d + 30, 4.4),
        ],
        0.9,
        "silver",
        5,
    )


def slot(k, x, d0, d1, w=7.2, h=11.0):
    k.at(x, (d0 + d1) / 2).box(w, d1 - d0, h, "sock", z=0.1, taper=0.25)
    bx(k, x - 1, x + 1, d0 + 3, d1 - 3, h + 0.1, h + 0.13, "dark")


def mainboard(m, arts):
    k = kit(arts, lay.ZB)
    x0, d0, x1, d1 = lay.MAIN
    sheet(k, "main", [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], lay.MAIN, "navy")
    for x, d, a, b, h, c in lay.CHIPS:
        k.at(x, d).box(a, b, h, "chip", z=0.1, taper=0.2, top=None if c == "chip" else c)
    for x, d, a, b, h in lay.COILS:
        k.at(x, d).box(a, b, h, "coil", z=0.1, taper=0.3, top="r36")
    for x, d, a, b, h in lay.CHOKES:
        k.at(x, d).box(a, b, h, "chip", z=0.1, taper=0.3)
        k.at(x, d).box(a - 2, b + 1.6, 1.2, "tin", z=0.1)
    for x, d, a, b, h in lay.SQUARE:
        k.at(x, d).box(a, b, h, "chip", z=0.1, taper=0.2)
    for rows, col in ((lay.TANTALS, "tant"), (lay.WHITE, "zinc")):
        for x, d, a, b, h in rows:
            k.at(x, d).box(a, b, h, col, z=0.1, taper=0.2)
    for x, d, a, h in lay.CANS:
        k.at(x, d).box(a + 0.6, a + 0.6, 1.4, "sock", z=0.05)
        k.tube([(a / 2, 1.4), (a / 2, h - 0.5), (a / 2 - 0.5, h)], "silver", "z", 16)
    for x, d, a, h in lay.PURPLE:
        k.at(x, d).box(a + 0.6, a + 0.6, 1.2, "sock", z=0.05)
        k.tube([(a / 2, 1.2), (a / 2, h - 0.4), (a / 2 - 0.4, h)], "silver", "z", 14)
        q = [0.5 + 2.1 * i / 6 for i in range(7)]
        n = k.at()._add([(x + a * 0.42 * math.cos(t), d + a * 0.42 * math.sin(t), h + 0.03) for t in q])
        k.poly(list(range(n, n + 7)), "purple")
    for x, d, a, b, h in lay.CRYSTALS:
        k.at(x, d).box(a, b, h, "silver", z=0.1, taper=0.6)
    for x, d in lay.BUTTONS:
        k.at(x, d).box(6, 6, 3.2, "zinc", z=0.1)
        k.tube([(1.7, 3.2), (1.7, 4.4)], "brass", "z", 10)
    for x, d, a, b, h in lay.HEADERS:
        k.at(x, d).box(a, b, h, "sock", z=0.1, taper=0.2)
    for x, d, a, b in lay.FOAM:
        k.at(x, d).box(a, b, 20, "foam", z=0.1, taper=0.3)
    bx(k, -72, 100, 413.0, 416.6, 0.1, 5.0, "foam")
    for x, d in lay.SCREWS:
        knob(k, x, d)
    for x, d in lay.CPUS:
        socket(k, x, d)
        for i in (-1, 1):
            for j in (-1, 1):
                k.at(x + i * lay.HOLES[0], d + j * lay.HOLES[1]).tube(
                    [(3.6, 0.02), (3.6, 2.4), (2.0, 2.4)], "silver", "z", 12
                )
    # memory slots with their latches
    a, b = lay.DIMM_D
    for x in lay.DIMMS:
        for s in (-1, 1):
            bx(k, x + s * 2.4 - 1.4, x + s * 2.4 + 1.4, a, b, 0.1, 7.4, "sock")
        bx(k, x - 1, x + 1, a, b, 0.1, 2.0, "sock")
        for d in (a - 1.4, b + 1.4):
            k.at(x, d).box(5.4, 4.6, 14.5, "sock", z=0.1, taper=0.4)
    for x, _, d1, a in lay.RISERS:
        slot(k, x, a, d1 - 1)
    cooler_north(k)
    a, b, c, d = lay.SOUTH
    k.at((a + c) / 2, (b + d) / 2).box(36, 36, 2.0, "chip", z=0.1)
    bx(k, a, c, b, d, 2.2, 5.0, "white")
    fins(k, lay.SOUTH, 5.0, 25.0, 18, "white", 1.0)
    spring(k, lay.SOUTH, 16.0)
    # lithium cell in its holder
    x, d = lay.BATTERY
    k.at(x, d).tube(
        [(11.4, 0.1), (11.4, 3.0), (10.0, 3.0, "silver"), (10.0, 4.4, "silver"), (9.4, 4.8, "silver")], "sock", "z", 24
    )
    bx(k, x - 1.6, x + 1.6, d + 1, d + 13, 4.85, 5.2, "silver")
    # black film under the graphics card and the socket it plugs into
    a, b, c, d = lay.VIDEO
    bx(k, a + 1, c - 1, b + 1, d - 2, 0.1, 0.4, "film")
    k.at(116, 648).box(38, 6, 5.0, "sock", z=0.4)
    for x, d in lay.VIDEO_SCREWS:
        k.at(x, d).tube([(2.6, 0.1), (2.6, lay.VIDEO_Z - 1.7 - lay.ZB)], "brass", "z", 6)
    # fingers and housings at the edge that meets the power board
    bx(k, -78.6, -75, 372, 394, -1.5, -0.1, "gold")
    for i in range(3):
        bx(k, -79.0, -66, 339 + 11 * i, 349 + 11 * i, 0.1, 8.4, "sock")
    # bodies behind the ports at the rear
    bx(k, 46.6, 79.0, 741, 756.0, 0.1, 13.6, "zinc")
    for x in (-29.14, -45.96):
        bx(k, x - 6, x + 6, 742, 752, 0.1, 9.6, "zinc")
    for x in (-58.92, -67.72):
        bx(k, x - 3.6, x + 3.6, 737, 746, 0.1, 13.8, "zinc")
    return [k.make("bits_main", m["inside"])]


def cooler_north(k):
    """Cooler of the memory controller: bronze fins between bright edges, two copper heat pipes on the plate that runs on."""
    a, b, c, d, e = lay.NORTH
    k.at((a + c) / 2, (b + d) / 2).box(42, 42, 2.4, "chip", z=0.1)
    bx(k, a - 1, e, b + 0.6, d - 0.6, 2.6, 5.6, "plate")
    fins(k, (a, b + 5, c, d - 5), 5.6, 34.0, 32, "bronze", 0.7)
    for q in (b + 2.5, d - 2.5):
        fins(k, (a, q - 2.5, c, q + 2.5), 5.6, 34.0, 32, "bronzel", 1.7)
    for s in (-1, 1):
        q = (b + d) / 2
        k.at().wire(
            [
                (20, q + s * 7, 7.6),
                (56, q + s * 7, 7.6),
                (66, q + s * 8, 7.8),
                (76, q + s * 15, 7.8),
                (83, q + s * 17, 7.6),
            ],
            2.7,
            "copper",
            8,
        )
    for x, y in ((a - 3, b + 20), (24, d + 4), (76, (b + d) / 2 - 1)):
        k.at(x, y).tube([(3.8, 0.1), (3.8, 6.4), (2.0, 6.6)], "silver", "z", 14)
    for x, y0, y1 in ((a - 3, b + 15, b + 25), (24, d - 1, d + 9)):
        bx(k, x - 5, x + 5, y0, y1, 3.0, 4.2, "plate")


def processor(m, arts, i):
    x, d = lay.CPUS[i]
    k = kit(arts, lay.ZB)
    k.at(x, d).box(37.5, 37.5, 1.4, "rampcb", z=3.9)
    k.box(31, 31, 2.6, "zinc", z=5.3, taper=0.5, top="ihs")
    pic(k, "lands", (x, d, 3.88), (-1, 0, 0), (0, 1, 0), 37.5, 37.5)
    return [k.make("bits_cpu", m["inside"])]


def cooler(m, arts, i):
    """Copper cooler: fins along the air stream, two solder seams across, four screws in its corners."""
    x, d = lay.CPUS[i]
    w, ln = lay.SINK
    z, top = 15.0 - lay.ZB, 41.1 - lay.ZB
    k = kit(arts, lay.ZB)
    k.at(x, d).box(w, ln, 3.4, "copper", z=z, floor=True)
    n = 38
    for j in range(n):
        q = (j - (n - 1) / 2) * w / n
        near = min(abs(abs(q) - lay.HOLES[0]), 99) < 6.6
        k.at(x + q, d, z + 3.4).box(0.7, ln - (21 if near else 0), top - z - 3.4, "copper")
    for s in (-1, 1):
        for q in (-0.38, 0, 0.38):
            k.at(x + q * w, d + s * 29.0, top - 0.3).box(w * 0.236, 3.4, 0.5, "solderc")
        for t in (-1, 1):
            k.at(x + s * lay.HOLES[0], d + t * lay.HOLES[1]).tube(
                [(3.0, 2.6), (3.0, z + 5.0), (4.4, z + 5.0), (4.4, z + 6.6), (3.2, z + 7.4)], "silver", "z", 14
            )
            k.at(x + s * lay.HOLES[0], d + t * lay.HOLES[1], z + 7.45).box(3.4, 0.8, 0.05, "dark")
            k.box(0.8, 3.4, 0.05, "dark")
    k.at(x, d, z - 0.05)
    k.quad([(15, -15, 0), (-15, -15, 0), (-15, 15, 0), (15, 15, 0)], [*(arts["xt"]["patch"]["grey"] * 2)])
    return [k.make("bits_sink", m["inmetal"])]


def memory(m, arts, slots=lay.FITTED):
    """Four fully buffered DIMMs under tin spreaders with their clips."""
    k = kit(arts, lay.ZB)
    mid = sum(lay.DIMM_D) / 2
    for i in slots:
        x = lay.DIMMS[i]
        k.at(x, mid).box(1.3, 133.35, 30.35, "rampcb", z=2.2, floor=True)
        bx(k, x - 0.72, x + 0.72, mid - 60, mid + 60, 2.25, 5, "gold")
        for s in (-1, 1):
            k.at(x + s * 1.7, mid).box(1.6, 127, 22.5, "zinc", z=8.6, taper=0.2, floor=True)
            for q in (-47, -17, 21, 48):
                k.at(x + s * 2.75, mid + q).box(0.5, 9, 18, "silver", z=14.6, floor=True)
        for q in (-47, -17, 21, 48):
            k.at(x, mid + q).box(6.0, 9, 0.6, "silver", z=32.6, floor=True)
    return [k.make("bits_ram", m["inside"])]


def riser(m, arts, i):
    """Riser card: one PCI Express connector on the side away from the drives' lock."""
    x, d0, d1, _ = lay.RISERS[i]
    z0, z1 = lay.RISER_Z
    p = lay.RISER_PLUG
    k = kit(arts)
    w, h, c = d1 - d0, z1 - z0, ((d0 + d1) / 2, (z0 + z1) / 2)
    pic(k, "riser1", (x + 0.8, *c), (0, 1, 0), (0, 0, 1), w, h)
    pic(k, "riser0", (x - 0.8, *c), (0, -1, 0), (0, 0, 1), w, h)
    for d, a, b in ((c[0], w, z1), (c[0], w, z0)):
        k.at().quad(
            [(x - 0.8, d - a / 2, b), (x + 0.8, d - a / 2, b), (x + 0.8, d + a / 2, b), (x - 0.8, d + a / 2, b)][
                :: 1 if b == z1 else -1
            ],
            [*(arts["xt"]["patch"]["navy"] * 2)],
        )
    for d, s in ((d0, 1), (d1, -1)):
        k.at().quad(
            [(x - 0.8 * s, d, z0), (x + 0.8 * s, d, z0), (x + 0.8 * s, d, z1), (x - 0.8 * s, d, z1)],
            [*(arts["xt"]["patch"]["navy"] * 2)],
        )
    bx(k, x - 12, x - 0.8, 610, 699, p - 4.2, p + 4.2, "sock")
    k.at().quad(
        [(x - 12.02, 696, p - 0.9), (x - 12.02, 613, p - 0.9), (x - 12.02, 613, p + 0.9), (x - 12.02, 696, p + 0.9)],
        [*(arts["xt"]["patch"]["dark"] * 2)],
    )
    bx(k, x - 6, x - 0.8, 600, 609.8, p - 3.2, p + 3.2, "sock")
    bx(k, x - 13.0, x - 9, 588, 602, p - 2.0, p + 2.0, "sock")
    return [k.make("bits_riser", m["inside"])]


def video(m, arts):
    """Graphics card, parts upwards, on four posts over the logic board; its Mini-DVI socket hangs below."""
    a, b, c, d = lay.VIDEO
    k = kit(arts, lay.VIDEO_Z)
    sheet(k, "video", [(a, b), (c, b), (c, d), (a, d)], lay.VIDEO, "navy")
    for x, y in lay.VIDEO_SCREWS:
        k.at(x, y).tube([(3.4, 0.05), (3.4, 1.4), (2.4, 2.2)], "silver", "z", 14)
    k.at(116, 648, -4.6).box(36, 5, 2.9, "sock", floor=True)
    bx(k, 147.8, 159.8, 731, 752.2, -8.6, -1.7, "zinc")
    k.at(152, 711).box(5, 5, 1.2, "tan", z=0.05)
    return [k.make("bits_video", m["inside"])]


def backplane(m, arts):
    k = kit(arts, lay.BACK_Z)
    sheet(k, "back", lay.BACK, lay.BACK_BOX, "navy")
    a, b, c, d = lay.BACK_SINK
    bx(k, a, c, b, d, 0.1, 2.4, "chip")
    bx(k, a, c, b, d, 2.4, 5.0, "white")
    fins(k, lay.BACK_SINK, 5.0, 19.0, 10, "white", 1.2)
    spring(k, lay.BACK_SINK, 11.0)
    x, y, w, h, t, name = lay.BACK_FLASH
    k.at(x, y).box(w, h, t, "chip", z=0.1, top=name)
    knob(k, *lay.BACK_KNOB, 13)
    x0, y0, x1, y1 = lay.BACK_PLUG
    bx(k, x0, x1, y0, y1, 0.1, 11.0, "sock")
    # the short lead to the power board
    for j in range(2):
        for i in range(8):
            x = x0 + 2.4 + 2.7 * i
            k.at().wire(
                [
                    (x, y1 - 1, 7.4 - 4 * j),
                    (x, y1 + 8, 8.4 - 4 * j),
                    (x, y1 + 17, 6.0 - 4 * j),
                    (x, y1 + 22, 2.0 - 3 * j),
                ],
                1.15,
                "sock",
                5,
            )
    bx(k, x0, x1, y1 + 21, y1 + 29, -1.4, 5.0, "sock")
    # serial ATA sockets that look at the three drives
    for x in lay.SATA:
        bx(k, x - 19, x + 19, 226.6, 236, -7.4, -1.7, "sock")
        bx(k, x - 16, x + 16, 225.4, 226.7, -5.4, -4.0, "sock")
    for x, y, a, b in ((-196, 243, 5, 5), (-150, 268, 9, 9), (-140, 350, 7, 7), (40, 240, 6, 6)):
        k.at(x, y).box(a, b, 1.4, "chip", z=0.1)
    k.at(-196, 285).box(6, 3, 2.4, "tant", z=0.1)
    return [k.make("bits_backplane", m["inside"])]


def power(m, arts):
    k = kit(arts, lay.POWER_Z)
    sheet(k, "power", lay.POWER, lay.POWER_BOX, "navy")
    knob(k, *lay.POWER_KNOB, 14)
    for x, d in lay.POWER_OUT:
        bx(k, x - 7.6, x + 7.6, d - 9, d + 5, 0.1, 12.0, "sock")
        for i in range(4):
            bx(k, x - 6 + 3.3 * i, x - 4.4 + 3.3 * i, d + 5, d + 5.05, 3, 10, "dark")
    for i in range(3):
        bx(k, -92, -80.0, 339 + 11 * i, 349 + 11 * i, 0.1, 8.0, "sock")
    bx(k, -92, -80.0, 372, 394, 0.1, 5, "sock")
    bx(k, -126, -98, 279, 289, 0.1, 9.0, "sock")
    for i in range(6):
        for j in range(2):
            bx(k, -123.4 + 4 * i, -120.8 + 4 * i, 281 + 3.6 * j, 283.4 + 3.6 * j, 9.1, 9.13, "dark")
    return [k.make("bits_power", m["inside"])]


def panel(m, arts):
    k = kit(arts, lay.PANEL_Z)
    sheet(k, "panel", lay.PANEL, lay.PANEL_BOX, "navy")
    x, d, w, b, h = lay.PANEL_PLUG
    bx(k, x - w / 2, x + w / 2, d - b / 2, d + b / 2, 0.1, h, "sock")
    for i in range(20):
        bx(k, x - 18 + 1.85 * i, x - 17.4 + 1.85 * i, d - b / 2 - 4, d - b / 2, 0.2, 2.2, "gold")
    k.at(-163, 45).box(13, 13, 1.2, "chip", z=0.1, top="smc")
    k.at(-128, 47).box(4.6, 10.6, 3.2, "silver", z=0.1, taper=0.7)
    for q in (-204.56, -171.4):  # small switches behind the two buttons
        k.at(q, 13).box(6, 5, 5.6, "sock", z=0.1)
    k.at(-111, 42).box(5, 5, 1, "chip", z=0.1)
    return [k.make("bits_panel", m["inside"])]
