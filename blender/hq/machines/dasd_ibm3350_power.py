"""Power of a 3350 module: the DC compartment with its capacitors, transformers and regulators, and the AC compartment with its cover off.

LOC 2 and LOC 4 of the maintenance manual name the parts and show where they are; the sizes are read from its drawings."""

from machines import dasd_ibm3350_layout as lay
from machines.ibm7094_wire import W


def transformer(k, x, y, z, w=120, d=100, h=120):
    k.slab(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + 6, "steel")
    k.slab(x - w / 2, x + w / 2, y - d * 0.27, y + d * 0.27, z + 6, z + h, "dark")
    k.on((x, y - d * 0.27 - 0.4, z + 6 + (h - 6) / 2)).label("lams", w, h - 6)
    k.at()
    for s in (-1, 1):
        u = x + s * w * 0.0
        k.slab(
            u - w * 0.3, u + w * 0.3, *sorted((y + s * d * 0.27, y + s * d * 0.5)), z + h * 0.2, z + h * 0.82, "coil", 6
        )
    k.on((x, y - d * 0.5 - 0.4, z + h * 0.51)).label("winding", w * 0.54, h * 0.5)
    k.at()
    for i in range(6):
        k.slab(x - w * 0.4 + i * w * 0.15, x - w * 0.4 + i * w * 0.15 + 9, y - 14, y + 14, z + h, z + h + 9, "phenol")
        k.at(x - w * 0.4 + i * w * 0.15 + 4.5, y, z + h + 9).tube([(3, 0), (3, 4)], "brass", "z", 8)
        k.at()


def can(k, x, y, z, r=36, h=130, col="blue"):
    k.at(x, y, z).tube([(r, 0), (r, h - 3), (r - 3, h)], col, "z", 24)
    k.tube([(r - 5, h), (r - 5, h + 1.5)], "black", "z", 20)
    for s in (-1, 1):
        k.at(x + s * r * 0.42, y, z).tube([(6, h + 1.5), (6, h + 8), (3, h + 9)], "bright", "z", 8)
    k.at()


def dc(arts, mat):
    """The tray of the DC compartment; its front with the filters is the closed model's own."""
    k = W(arts, mat)
    a = lay.LEFT[1]
    x0, x1, y0, y1, z0, z1 = a + 24, a + 492, -362, 190, 104, 500
    k.slab(x0, x1, y0, y1, z0, z0 + 5, "zinc")
    k.slab(x0, x1, y0, y0 + 4, z0 + 5, z1, "zinc")
    k.slab(x0, x0 + 4, y0 + 4, y1, z0 + 5, z0 + 190, "zinc")
    k.slab(x1 - 4, x1, y0 + 4, y1, z0 + 5, z0 + 190, "zinc")
    f = z0 + 5
    tops = []
    for i in range(5):
        for j in (0, 1):
            x, y = x0 + 54 + 88 * i, y0 + 60 + 84 * j
            h = 238 - 30 * j if i < 3 else 200
            can(k, x, y, f, 37, h, ("blue", "blue", "can", "blue", "can")[(i + j) % 5])
            tops.append((x, y, f + h + 9))
        k.slab(x0 + 44 + 88 * i, x0 + 64 + 88 * i, y0 + 50, y0 + 154, f + 247, f + 250, "copper") if i < 3 else None
    transformer(k, x0 + 90, y0 + 280, f, 140, 124, 178)
    transformer(k, x0 + 250, y0 + 280, f, 120, 110, 150)
    # finned blocks of the power amplifiers and the two regulators behind them
    for i, h in enumerate((250, 250, 210)):
        x = x0 + 352 + 40 * i
        k.slab(x - 14, x - 8, y0 + 220, y0 + 400, f, f + h, "dark")
        for q in range(9):
            k.slab(x - 8, x + 14, y0 + 224 + 20 * q, y0 + 228 + 20 * q, f + 6, f + h, "dark")
        for q in range(3):
            k.at(x - 14, y0 + 256 + 54 * q, f + h - 44).tube([(18, -9), (18, -6), (11, -6), (11, 0)], "steel", "x", 14)
            k.at()
    strip = k.strip(x0 + 230, y0 + 470, f, 14, 24, 44)
    cols = ("yellow", "red", "black", "blue", "orange", "white", "green")
    for i, (x, y, z) in enumerate(strip[0]):
        u, v, w = tops[i % 10]
        k.cord(
            [
                (x, y, z),
                (x, y - 16, z + 60),
                (x * 0.6 + u * 0.4, (y + v) / 2, f + 215),
                (u, v + 44, w + 6),
                (u + (16 if i % 2 else -16), v, w - 2),
            ],
            2.2,
            cols[i % 7],
            5,
            3,
        )
    k.loom([(x0 + 210, y1 - 30, f + 16), (x0 + 210, y1 - 20, f + 120), (x0 + 220, y1 - 40, f + 200)], cols, 2.2, 5)
    return [k.out("dc_tray")]


def ac(arts, mat):
    """AC compartment seen from above without its cover: contactor, circuit breakers, relays, transformer, outlet."""
    k = W(arts, mat)
    a = lay.LEFT[1]
    x0, x1, y0, y1, z0 = a + 24, a + 490, -330, -60, 530
    k.slab(x0, x1, y0, y1, z0, z0 + 4, "zinc")
    for p in ((x0, x1, y0, y0 + 3), (x0, x1, y1 - 3, y1), (x0, x0 + 3, y0 + 3, y1 - 3), (x1 - 3, x1, y0 + 3, y1 - 3)):
        k.slab(*p, z0 + 4, z0 + 70, "zinc")
    f = z0 + 4
    transformer(k, x0 + 74, y0 + 66, f, 100, 84, 108)
    k.slab(x0 + 12, x0 + 74, y1 - 104, y1 - 14, f, f + 92, "black", 3)  # contactor K201
    for i in range(3):
        k.at(x0 + 26 + 17 * i, y1 - 90, f + 92).tube([(5, 0), (5, 4)], "brass", "z", 8)
        k.at(x0 + 26 + 17 * i, y1 - 28, f + 92).tube([(5, 0), (5, 4)], "brass", "z", 8)
        k.at()
    k.slab(x0 + 84, x0 + 178, y1 - 92, y1 - 14, f, f + 74, "dark", 2)  # breakers
    for i in range(3):
        k.slab(x0 + 92 + 29 * i, x0 + 112 + 29 * i, y1 - 74, y1 - 34, f + 74, f + 77, "black")
        k.slab(x0 + 97 + 29 * i, x0 + 107 + 29 * i, y1 - 64, y1 - 50, f + 77, f + 88, "white", 2)
    k.slab(x0 + 196, x0 + 250, y1 - 50, y1 - 6, f + 20, f + 90, "white", 2)  # convenience outlet
    k.at(x0 + 292, y1 - 46, f + 32).tube([(27, -44), (27, 44)], "can", "x", 20)
    k.at()
    for x, y in ((206, 60), (262, 60), (330, 110), (330, 46), (424, 110)):  # relays K202, K203, K351, K331, K361
        k.relay(x0 + x, y0 + y, f, 42, 46, 74)
    ends = k.strip(x0 + 236, y0 + 122, f, 8, 13, 28)
    more = k.strip(x0 + 400, y0 + 40, f, 6, 13, 28)
    cols = ("black", "red", "white", "blue", "yellow", "green")
    for i, (x, y, z) in enumerate(ends[1]):  # to the front terminals of the breakers
        u = x0 + 92 + 11 * i
        k.cord(
            [(x, y, z), (x, y + 10, z + 26), (x - 40, y + 14, z + 48), (u + 4, y1 - 112, f + 66), (u, y1 - 91, f + 58)],
            2,
            cols[i % 6],
            5,
            4,
        )
    for i, (x, y, z) in enumerate(more[1]):  # three to the contactor, three to the capacitor
        if i < 3:
            u = x0 + 26 + 17 * i
            way = [
                (x - 60, y + 90, f + 104),
                (x0 + 220, y1 - 60 + 9 * i, f + 98),
                (u + 30, y1 - 34 + 4 * i, f + 100),
                (u, y1 - 28, f + 95),
            ]
        else:
            way = [
                (x - 6, y + 50, f + 66),
                (x0 + 372, y1 - 56 + 9 * (i - 3), f + 44),
                (x0 + 337, y1 - 56 + 9 * (i - 3), f + 34),
            ]
        k.cord([(x, y, z), (x, y + 12, z + 24), *way], 2, cols[i], 5, 4)
    for i, (x, y, z) in enumerate(ends[0]):
        k.cord(
            [
                (x, y, z),
                (x, y - 16, z + 40),
                (x - 60, y - 40, z + 62),
                (x0 + 128 + 2 * i, y0 + 60, f + 96),
                (x0 + 40 + 9 * i, y0 + 66, f + 122),
            ],
            2,
            cols[(i + 2) % 6],
            5,
            3,
        )
    return [k.out("ac_tray")]
