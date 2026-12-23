"""The power board of the Dragon 32 ("Iss. 3"): rectifiers, smoothing capacitors and three regulators on a finned heat sink, the
television modulator, and the monitor socket, power switch and supply socket along its rear edge."""

import math

import geo
from machines import dragon32_layout as lay
from machines.dragon32_inside import COL, RECTS, disc, kit, lying, slab
from machines.dragon32_layout import ZB


def board(m):
    x0, x1, y0, y1 = lay.PWR

    def on(name, flip):
        u0, v0, u1, v1 = RECTS[name][0]

        def uv(x, y):
            t = (x - x0) / (x1 - x0)
            return u0 + (u1 - u0) * (1 - t if flip else t), v0 + (v1 - v0) * (y - y0) / (y1 - y0)

        return uv

    return slab(
        (m["bits"],),
        "bits_power",
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
        lay.PWR_SCREWS,
        1.9,
        (0, on("power", False)),
        (0, on("powerback", True)),
        COL["bluepcb"],
    )


def power_board(m):
    k = kit()
    for i, (y, r) in enumerate(lay.DIODES):
        k.at(-26.7, y, ZB)
        k.axial(8.6 if r > 2 else 5.6, r, 13.2, "black", "s_big", n=10 if i % 2 else 12)
    for (x, y), turn in zip(lay.BIGCAPS, (0, 180), strict=True):
        lying(k.at(x, y, ZB, turn), 17.4, 41.0, "lilac", "lilac", 24)
        for s in (-1, 1):
            k.wire([(s * 20, 0, 8.8), (s * 22.8, 0, 8.6), (s * 23.2, 0, 7.6), (s * 23.2, 0, -0.2)], 0.45)
    lying(k.at(-14.9, 326.2, ZB, 90), 9.0, 19.0, "gold5", "cap5", 16)
    lying(k.at(105.2, 321.7, ZB, 90), 10.0, 24.0, "cap", "cap8", 16)
    for x, y, h, e in ((-14.9, 326.2, 4.6, 15.2), (105.2, 321.7, 5.1, 15.7)):
        k.at(x, y, ZB)
        for s in (-1, 1):
            k.wire([(0, s * (e - 6), h), (0, s * (e - 0.6), h), (0, s * e, -0.2)], 0.42)
    k.at(-5.9, 324, ZB, 90).axial(11.4, 2.4, 20, "magenta", "s_r5", n=12)
    k.at(-45.3, 305.3, ZB).box(16.6, 4.2, 9.6, "film", z=0.2, taper=0.3)  # C1
    k.at(-43.5, 309.4, ZB).box(6.4, 1.8, 3.0, "ochre", z=0.4, taper=0.3)  # C2
    k.at(-43.5, 299.7, ZB).axial(6.3, 1.2, 13, "resistor", "s_n", n=8)  # R2
    for x in (-17.2, -3.6):
        k.at(x, 290.5, ZB).box(4.4, 16.8, 11.4, "film", z=0.2, taper=0.3)
    for x in (-13.3, -9.8):
        k.at(x, 290.5, ZB, 90).axial(6.3, 1.2, 13, "resistor", "s_o", n=8)
    k.at(-90.9, 300.2, ZB, 90).axial(6.3, 1.2, 12.5, "resistor", "s_r", n=8)
    disc(k.at(95.7, 332.0, ZB, 90), 7.6, 10, "ochre")
    # REG 3 stands free beside the heat sink, its metal back to the left
    k.at(97.4, 321.6, ZB).box(3.2, 10.0, 9.0, "chip", x=0.8, z=4.4, taper=0.3)
    k.box(0.9, 10.0, 15.2, "plate", x=-1.2, z=4.6)
    k.at(95.72, 321.6, ZB + 17.0, 0, -90).tube([(1.8, 0), (1.8, 0.05)], "black", "z", 12)
    for i in range(3):
        k.at(97.4, 319.0 + 2.54 * i, ZB).box(0.6, 0.9, 5.0, "pin", x=-0.6, z=-0.2)
    x, y = lay.PL10
    for i in range(9):  # wires of the ribbon, soldered in
        k.at(x + (i - 4) * 3.96, y, ZB).tube([(1.2, 0), (0.6, 1.0), (0.5, 2.6)], "solder", "z", 8)
    return [board(m), k.make("bits_powerparts", m["bits"])]


def heat_sink(m):
    """Aluminium section, four fins along each long side, with REG 1 and REG 2 screwed on."""
    x0, x1, y0, y1 = lay.SINK
    z0, z1, top, t = ZB + 2.2, ZB + 4.6, ZB + 16.6, 1.5
    pts = [(y0, z0), (y1, z0)]
    for a in (0, 4.8, 9.6, 14.4):  # from the rear edge inwards
        pts += [(y1 - a, top), (y1 - a - t, top), (y1 - a - t, z1)]
        if a < 14:
            pts.append((y1 - a - 4.8, z1))
    for a in (14.4, 9.6, 4.8, 0):
        pts += [(y0 + a + t, z1), (y0 + a + t, top), (y0 + a, top)]
        if a > 0:
            pts.append((y0 + a, z1))
    ob = geo.prism("sink", pts, "x", x0, x1, m["alu"])
    geo.cut(ob, [geo.cylinder("t", 1.9, z0 - 2, z1 + 2, "z", None, (80.4, 321.0), 12)])
    k = kit()
    x, y = lay.TO3
    cx = x
    hull = []
    for i in range(7):  # flange: two small ends, a wide middle
        a = math.radians(-60 + 20 * i)
        hull.append((cx + 15.1 + 4.6 * math.cos(a), y + 4.6 * math.sin(a)))
    hull += [(cx + 6.0, y + 12.4), (cx, y + 13.2), (cx - 6.0, y + 12.4)]
    hull += [(2 * cx - a, 2 * y - b) for a, b in hull[:7]]
    hull += [(cx - 6.0, y - 12.4), (cx, y - 13.2), (cx + 6.0, y - 12.4)]
    k.at(cx, y, z1).tube([(11.2, 1.7), (11.2, 2.5), (10.0, 2.7), (10.0, 7.6), (9.3, 8.5)], "cantop", "z", 28)
    flange = geo.prism("flange3", hull, "z", z1, z1 + 1.7, m["steel"])
    k.at(cx + 0.4, y, z1 + 8.56, 90).label("lm309", 11.6, 11.6)
    for s in (-1, 1):
        k.at(cx + s * 15.1, y, z1 + 1.7).tube(
            [(2.7, 0), (2.7, 1.0), (1.4, 1.1), (1.4, 2.4), (1.0, 2.7)], "brass" if s > 0 else "pin", "z", 6
        )
        k.at(cx + s * 4.8, y, z1).tube([(0.5, -5.0), (0.5, 0)], "pin", "z", 6)
    x, y = lay.REG2
    k.at(x, y, z1).box(15.4, 10.0, 1.3, "plate", x=-0.9)
    k.at(x + 2.6, y, z1 + 1.3).box(9.0, 10.0, 3.2, "chip", taper=0.3)
    k.at(x + 2.6, y, z1 + 4.54, 90).label("reg", 9.2, 8.2)
    k.at(x - 5.4, y, z1 + 1.3).screw(2.6, 0, 1.6)
    for i in (-1, 0, 1):
        k.at(x, y + i * 2.54, z1).wire([(6.8, 0, 2.4), (8.6, 0, 2.2), (9.3, 0, 1.2), (9.3, 0, -4.8)], 0.42)
    return [ob, flange, k.make("bits_sink", m["bits"])]


def modulator(m):
    a, b, c, d = lay.MOD
    cx, cy, w, h, top = (a + b) / 2, (c + d) / 2, b - a, d - c, 30.4
    lp = lambda i, z: geo.xy(geo.rrect(w - 2 * i, h - 2 * i, max(0.2, 1.2 - i), 2, cx, cy), z)  # noqa: E731
    p = [geo.loft("can", [lp(1.6, 20.4), lp(0, 20.4), lp(0, top - 0.9), lp(0.9, top)], m["modtin"], True, True)]
    k = kit()
    k.at(cx, cy, ZB).box(w - 1.9, h - 1.9, 14.0, "black", z=0.4)
    for n, ln, side in ((8, h, 1), (4, w, 0)):  # tongues of the lid over each side
        for i in range(n):
            q, s2 = (i - (n - 1) / 2) * ln / n, ln / n - 2.4
            for s in (-1, 1):
                size = (0.7, s2, 9.4) if side else (s2, 0.7, 9.4)
                at = (cx + s * (w / 2 - 0.5), cy + q, 11.2) if side else (cx + q, cy + s * (h / 2 - 0.5), 11.2)
                p.append(geo.box("tongue", size, at, m["modtin"], 0))
    for x, y in ((-119.6, 337.4), (-103.6, 322.4), (-121.4, 314.4), (-113.0, 299.4)):
        k.at(x, y, top).tube([(2.1, 0.02), (2.1, 0.05)], "black", "z", 16)
        k.tube([(1.2, 0.05), (1.2, 0.08)], "tin", "z", 10)
    k.at(-106.6, 341.4, top + 0.05).label("astec", 15.0, 27.0)
    k.at(0, 299.3, 17.2).tube([(6.9, -130.4), (6.9, -129.0), (6.0, -127.6)], "tin", "x", 20)
    for x in (-124, -118, -111, -104):
        k.at(x, 0, ZB).wire([(0, c + 1.4, 2.2), (0, 291.0, 2.0), (0, 290.4, 1.0), (0, 290.4, -0.2)], 0.4)
    return [*p, k.make("bits_modulator", m["bits"])]


def rear_connectors(m):
    """Bodies behind the monitor socket, the power switch and the nine-pin supply socket."""
    k = kit()
    x = lay.MONITOR_X
    k.at(x, 357.6, ZB).box(20.1, 10.6, 16.9, "socket", taper=0.2)
    for s in (-1, 1):
        k.box(1.8, 8.0, 15.0, "socket", x=s * 9.1, y=-8.4)
    for i, (a, b) in enumerate(((-7, 350), (-3.6, 347.4), (0, 350.6), (3.6, 347.4), (7, 350))):
        z = 12.0 - 1.4 * abs(i - 2)
        k.at(x + a, 0, ZB).wire(
            [(-a * 0.25, 353, z), (0, b + 0.8, z - 0.6), (0, b, z - 2.4), (0, b, -0.2)], 0.45, "tin"
        )
    x = lay.SWITCH_X
    k.at(x, 336.4, ZB).box(9.4, 48.0, 5.0, "switchblue", taper=0.1)
    k.box(8.8, 47.0, 4.8, "cream", z=5.0, taper=0.7)
    k.box(2.4, 34.0, 0.8, "tin", y=4, z=9.8)
    for i in range(7):
        for s in (-1, 1):
            k.box(0.7, 1.4, 1.6, "brass", x=s * 2.9, y=-20.4 + 5.2 * i, z=9.4)
    k.at(x, 0, 13.0).tube([(2.4, 359.6), (2.4, 363.6)], "cream", "y", 12)
    turn = [(3.2 * math.cos(i * math.pi / 3), 360.4 + i * 0.13, 3.2 * math.sin(i * math.pi / 3)) for i in range(19)]
    k.wire(turn, 0.26, "tindark")
    x = lay.DE9_X
    for s in (-1, 1):
        k.at(x, 354.4, ZB).box(7.4, 15.0, 9.6, "socket", x=s * 11.8, taper=0.2)
        k.at(x + s * 12.4, 350.6, ZB + 9.6).tube(
            [(2.8, 0), (2.8, 1.8), (1.4, 1.8), (1.4, 3.6), (0.9, 3.9)], "tin", "z", 6
        )
    k.at(x, 361.2, ZB).box(31.0, 2.4, 11.4, "socket")
    k.at(x, 363.35, 2.9).box(35.0, 0.3, 4.4, "black")  # shades below the supply socket and round the switch
    k.at(x, 365.2, 7.8).box(18.2, 2.6, 0.3, "black", floor=True)
    k.at(lay.SWITCH_X, 0, 13.4).tube([(7.0, 364.9), (7.0, 365.3)], "black", "y", 24)
    k.at(x, 359.0, 13.7).box(17.0, 2.6, 7.6, "white", z=-3.8)
    k.at(x, 349.6, ZB).box(17.0, 6.0, 2.0, "socket")
    for n, y, z in ((5, 352.0, 8.0), (4, 349.4, 5.2)):
        for i in range(n):
            q = (i - (n - 1) / 2) * 2.77
            k.at(x + q, 0, ZB).wire([(0, 358.4, z), (0, y + 1.0, z), (0, y, z - 1.0), (0, y, -0.2)], 0.5, "gold", 5)
    return [k.make("bits_rear", m["bits"])]


__all__ = ["heat_sink", "modulator", "power_board", "rear_connectors"]
