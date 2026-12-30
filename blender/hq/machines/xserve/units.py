"""What else is inside the Xserve: cages in the chassis, power supply, optical drive, lock rod, fans, air duct and cables."""

import math

from machines.xserve import layout as lay
from machines.dc5800.units import bx, fan, pic
from machines.xserve.board import kit


def plate(k, pts, z0, z1, col, name=None, box=None):
    """Flat sheet through (x, d) points; `name` prints its upper face with a picture that covers `box`."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True)) < 0:
        pts = pts[::-1]
    n, c = k.at()._add([(x, y, z1) for x, y in pts]), len(pts)
    uv = col
    if name:
        u0, v0, u1, v1 = k.rects[name][0]
        a, b, x1, y1 = box
        uv = [(u0 + (u1 - u0) * (x - a) / (x1 - a), v0 + (v1 - v0) * (y - b) / (y1 - b)) for x, y in pts]
    k.poly(list(range(n, n + c)), uv)
    n = k._add([(x, y, z0) for x, y in pts])
    k.poly(list(range(n + c - 1, n - 1, -1)), col)
    for (x, y), (p, q) in zip(pts, [*pts[1:], pts[0]], strict=True):
        n = k._add([(x, y, z0), (p, q, z0), (p, q, z1), (x, y, z1)])
        k.poly([n, n + 1, n + 2, n + 3], col)


def case(m, arts):
    """What stays in the chassis: the plate over the drives, the cage of the power supplies, film and studs on the floor."""
    k = kit(arts)
    z = lay.CAGE_Z
    plate(k, [(-219, 9), (219, 9), (219, 232.8), (-219, 232.8)], z - 0.8, z, "case", "cage", (-219, 9, 219, 232.8))
    bx(k, -219, 219, 232.1, 232.8, z - 5, z - 0.8, "case")
    for x in (-218.6, -109.7, -55, 55, 109.7, 218.6):  # walls between the bays, seen from behind
        bx(k, x - 0.5, x + 0.5, 60, 224, 1.05, z - 0.8, "cased")
    plate(k, [(-219, 417), (-76, 417), (-76, 760.4), (-219, 760.4)], 41.8, 42.6, "case", "roof", (-218, 417, -76, 761))
    bx(k, -76.8, -76, 417, 758, 1.05, 41.8, "case")
    bx(k, -149.6, -148.8, 417, 698, 1.05, 41.8, "case")
    plate(k, [(-75, 330), (219, 330), (219, 750), (-75, 750)], 1.05, 1.3, "film")
    for x, d in lay.SCREWS:
        k.at(x, d).tube([(3.0, 1.2), (3.0, lay.ZB - 1.7)], "silver", "z", 6)
    for x, d in ((-30, 285), (90, 285), (180, 300), (-150, 382)):
        k.at(x, d).tube([(2.4, 1.0), (2.4, 3.2), (1.6, 3.4)], "silver", "z", 10)
    # holder of the lock rod and the hook that holds the optical drive
    k.at(-188, 202, z).box(22, 26, 3.2, "nylon", z=0.02, taper=0.4)
    for i in range(6):
        k.at(-195 + 2.4 * i, 194, z + 3.24).box(1.0, 7, 0.02, "dark")
    k.at(84, 118, z).box(9, 24, 1.4, "case", z=0.02)
    k.at(196, 217, z).box(10, 9, 6, "zinc", z=0.02, taper=0.3)
    return [k.make("bits_case", m["inmetal"])]


def supply(m, arts, seat=0):
    """The long tin box of the power supply with its label; its rear face is the closed model's."""
    k = kit(arts)
    q = -72.7 * seat
    bx(k, q - 148.3, q - 77.8, 417.6, 724.9, 1.05, 41.2, "case")
    pic(k, "psulabel", (q - 113, 560, 41.23), (1, 0, 0), (0, 1, 0), 60, 110)
    for x in (-131, -95):
        bx(k, q + x - 14, q + x + 14, 414.0, 417.8, 8, 20, "sock")
    for i in range(14):
        bx(k, q - 143.5 + 4.6 * i, q - 141 + 4.6 * i, 417.55, 417.62, 26, 36, "dark")
    return [k.make("bits_psu", m["inmetal"])]


def optical(m, arts):
    z0, z1 = lay.OPTICAL_Z
    k = kit(arts)
    plate(k, list(lay.OPTICAL), z0, z1 - 0.8, "zinc")
    p = lay.OPTICAL
    plate(
        k,
        [(p[0][0] + 0.8, 14), (p[1][0] - 0.8, 14), (p[2][0] - 0.8, 107.6), (195.6, 137.2), (92.8, 137.2)],
        z1 - 0.8,
        z1,
        "zinc",
    )
    pic(k, "yellow", (144, 87, z1 + 0.03), (1, 0, 0), (0, 1, 0), 84, 90)
    for x, d in ((95, 17), (215, 17), (95, 134), (196, 133), (215, 104)):
        k.at(x, d, z1).tube([(1.5, 0.02), (1.2, 0.3)], "steeld", "z", 10)
    bx(k, 100, 121, 138, 140.4, 32.6, 38.6, "sock")
    bx(k, 100, 206, 12.95, 13.0, 33, 41, "dark")
    pic(k, "disk_b", (150, 74, z0 - 0.02), (-1, 0, 0), (0, 1, 0), 60, 87)
    return [k.make("bits_optical", m["inmetal"])]


def strip(k, rows, name=None, col="orange", t=0.35):
    """Flat cable through pairs of edge points, painted on both faces."""
    u = None
    if name:
        u = k.rects[name][0]
    lens = [0.0]
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        lens.append(lens[-1] + max(math.dist(a, c), math.dist(b, d)))
    k.at()
    for face in (0, 1):
        idx = []
        for i, (a, b) in enumerate(rows):
            p, q = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
            along = [q[0][j] - p[0][j] + q[1][j] - p[1][j] for j in range(3)]
            side = [b[j] - a[j] for j in range(3)]
            nx = (
                side[1] * along[2] - side[2] * along[1],
                side[2] * along[0] - side[0] * along[2],
                side[0] * along[1] - side[1] * along[0],
            )
            s = t * face / (math.hypot(*nx) or 1)
            idx.append(k._add([[a[j] + nx[j] * s for j in range(3)], [b[j] + nx[j] * s for j in range(3)]]))
        for i, (a, b) in enumerate(zip(idx, idx[1:], strict=False)):
            q = [a, a + 1, b + 1, b]
            uv = col
            if u:
                v0, v1 = (
                    u[1]
                    + (u[3] - u[1])
                    * (
                        (lens[i + e] / 60) % 1.0
                        if e == 0
                        else min((lens[i] / 60) % 1.0 + (lens[i + 1] - lens[i]) / 60, 1)
                    )
                    for e in (0, 1)
                )
                uv = [(u[0], v0), (u[2], v0), (u[2], v1), (u[0], v1)]
            k.poly(q if face else q[::-1], uv if face or col == uv else uv[::-1])


def flex(m, arts):
    """Orange film cable of the optical drive: over the plate, along the drives' rear edge and the right wall to the logic board."""
    k, z = kit(arts), lay.CAGE_Z
    w = 6.5
    x = 110.0
    rows = [
        ((x - w, 141.0, 36.0), (x + w, 141.0, 36.0)),
        ((x - w, 144.0, z + 0.5), (x + w, 144.0, z + 0.5)),
        ((x - w, 233.4, z + 0.5), (x + w, 233.4, z + 0.5)),
        ((x - w, 235.0, z - 1), (x + w, 235.0, z - 1)),
        ((x - w, 235.0, 19), (x + w, 235.0, 19)),
    ]
    strip(k, rows, "flex")
    strip(k, [((x - 6, 235.6, 28.6), (x - 6, 235.6, 18.6)), ((214.6, 235.6, 28.6), (214.6, 235.6, 18.6))])
    strip(k, [((215.4, 235.6, 28.6), (215.4, 235.6, 18.6)), ((215.4, 338, 28.6), (215.4, 338, 18.6))])
    strip(
        k,
        [((215.0, 330, 24), (215.0, 342, 24)), ((206, 330, 16), (206, 342, 16)), ((189, 330, 14.2), (189, 342, 14.2))],
    )
    bx(k, 188, 206, 331, 341, 11.4, 14.0, "sock")
    k.at(x, 140.6, 32.0).box(20, 2.6, 7.4, "orange", z=0)
    return [k.make("bits_flex", m["inside"])]


def lock_rod(m, arts):
    """Rod from the key's hole in the bezel to the latch over the drives."""
    k = kit(arts)
    x, z = -187.97, 36.73
    k.at(x, 0, z)
    k.tube(
        [
            (1.5, 9.4),
            (1.5, 14),
            (2.3, 14.2),
            (2.3, 96),
            (3.4, 96.2),
            (3.4, 99),
            (2.3, 99.2),
            (2.3, 178),
            (3.4, 178.2, "nylon"),
            (3.4, 196, "nylon"),
            (2.3, 196.2),
        ],
        "silver",
        "y",
        14,
    )
    k.tube([(2.6, 38), (2.6, 48)], "sock", "y", 14)
    k.at(x, 200.6, z - 3.4).box(12, 4, 7.6, "steeld", floor=True)
    return [k.make("bits_rod", m["inmetal"])]


def fans(m, arts):
    """Seven fans side by side in a tin box whose lid reaches over the drives' backplane."""
    k = kit(arts)
    x0, d0, x1, d1 = lay.FAN_BOX
    plate(k, [(x0, 236), (-57, 236), (-57, 243), (x1, 243), (x1, d1), (x0, d1)], 41.8, 42.5, "cover")
    for x in (x0, x1 - 0.8):
        bx(k, x, x + 0.8, 254, d1, 3.4, 41.8, "cover")
    bx(k, x0, x1, 254, d1, 3.4, 4.0, "cover")
    for i in range(8):
        x = -65.6 - 21.43 + 42.86 * i
        for d in (256, 318.4):
            k.at(min(max(x, x0 + 1.6), x1 - 1.6), d, 4.0).box(2.0, 1.2, 37.8, "cover")
    for x in (-40, 62, 164):
        k.at(x, 262, 42.5).tube([(2.6, 0.01), (2.6, 0.3), (1.4, 0.32)], "zinc", "z", 6)
    metal = k.make("bits_fanbox", m["inside"])
    k = kit(arts)
    for x in lay.FAN_X:
        fan(k, x, 23.0, 258, 316, 18.9, 17.8, 3.4)
        for s, c in ((-1, "brass"), (1, "brass")):
            k.at(x, 261.4 if s < 0 else 317.0, 23.0, rx=90 if s < 0 else -90).tube(
                [(3.0, 0), (3.0, 1.7), (1.0, 1.8)], c, "z", 10
            )
    bx(k, -91.6, -88.05, 266, 284, 26, 36, "sock")
    return [metal, k.make("bits_fans", m["inside"])]


def duct(m, arts):
    """Dark plastic sheet that closes the space over the coolers, with its lip down beside the memory."""
    k = kit(arts)
    plate(k, list(lay.DUCT), 41.7, 42.4, "duct")
    bx(k, 100.2, 101, 357, 490, 21, 41.7, "duct")
    bx(k, 101, 213, 355.2, 356, 34, 41.7, "duct")
    bx(k, -109, -76, 412.2, 413, 34, 41.7, "duct")
    for x, d in ((-99, 272), (-10, 330), (47, 330), (108, 330), (206, 330)):
        k.at(x, d, 42.4).tube([(2.8, 0.01), (2.8, 0.25), (1.6, 0.4)], "silver", "z", 12)
        k.at(x, d, 42.81).box(2.2, 0.5, 0.02, "dark")
    for x, d in ((-52, 336), (58, 336), (150, 336), (-52, 462), (58, 462)):
        k.at(x, d, 42.4).tube([(3.3, 0.01), (3.0, 0.2)], "ductd", "z", 16)
    return [k.make("bits_duct", m["inside"])]


def cables(m, arts):
    """Taped flat cable of the panel board, which goes on as a braided lead to the rear of the logic board."""
    k = kit(arts)
    z = lay.CAGE_Z
    x = -99.0
    bx(k, x - 18, x + 18, 70.8, 78, z + 3.6, z + 11.0, "sock")
    rows = [
        ((x - 15, 78, z + 7), (x + 15, 78, z + 7)),
        ((x - 15, 86, z + 2.4), (x + 15, 86, z + 2.4)),
        ((x - 15, 236, z + 2.4), (x + 15, 236, z + 2.4)),
        ((x - 9, 252, z + 1.2), (x + 8, 252, z + 1.2)),
        ((x - 4, 268, z - 2), (x + 3, 268, z - 2)),
    ]
    strip(k, rows, "ribbon", t=1.3)
    k.at(x, 100, z + 3.8).box(30.6, 28, 0.2, "sock")
    k.at(x, 224, z + 3.8).box(30.6, 24, 0.2, "sock")
    path = [
        (-99.5, 264, z - 2),
        (-99, 280, 25),
        (-98, 318, 23),
        (-90, 338, 23),
        (-76, 360, 23),
        (-71.7, 380, 23),
        (-71.7, 480, 23),
        (-71.7, 586, 23),
        (-70, 606, 21),
        (-66, 618, 17),
    ]
    k.at().lead(path, 2.9, "sock", 8, 4)
    k.at(-65, 624.5, lay.ZB + 7.2).box(6.6, 15, 6, "sock", floor=True)
    for i in range(6):
        q = -68 + 1.2 * i
        k.at().wire(
            [(-69, 610, 19.4), (q, 617, 20.6), (q, 619 + 1.6 * i, 19.0)], 0.5, ("wred", "white", "wblack")[i % 3], 4
        )
    return [k.make("bits_cables", m["inside"])]


def drive_board(m, arts, i):
    """Controller of a hard disk, seen when the module is held up."""
    from machines.xserve.front import MODULES

    k = kit(arts)
    x = sum(MODULES[i]) / 2
    pic(k, "disk_b", (x, 77.3 + 73.5, 4.98), (-1, 0, 0), (0, 1, 0), 101, 146.4)
    bx(k, x - 17, x + 17, 224.35, 224.6, 6.6, 12.4, "sock")
    return [k.make("bits_disk", m["inside"])]
