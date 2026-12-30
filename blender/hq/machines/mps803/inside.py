"""What the case of the MPS-803 hides: circuit board, transformer, mains filter and switch in the base, the motors and gears of the
frame unit. Places from the photographs of an opened printer and the exploded views of the service manual; heights are ESTIMATES."""

import bits
import geo
import pipeline as pl
from machines.mps803 import layout as lay
from machines.ibm5160.boards import chips, Kit, sheet, small


def metals(a):
    return {"bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/mps_inside.png"), "zinc": pl.material("zinc", "#b4b8b4", 0.42, 0.6), "gilt": pl.material("gilt", "#b59b5e", 0.34, 0.8)}


def outline():
    b, (cw, cd) = lay.board(), lay.BOARD_CUT
    return [(0, 0), (cw, 0), (cw, cd), (b.w, cd), (b.w, b.h), (0, b.h)]


def mainboard(m, arts):
    b = lay.board()
    x0, y0, z0 = lay.BOARD
    k = Kit(arts, (x0, y0, z0))
    sheet(k, b, outline())
    chips(k, b)
    small(k, b)

    def px(x, y):
        return b.mm(x, y)

    for x, d in ((365, 29.5), (474, 26)):  # the two large capacitors
        a, h = px(x, 578)
        k.at(a, h).tube([(d / 2 - 0.8, 0.3), (d / 2, 1.2), (d / 2, 23.5), (d / 2 - 1.2, 25), (d / 2 - 2, 24.6)], "capwrap", "z", 28)
        k.at(a, h, 25.02, 24).box(3, d - 6, 0.05, "capstripe", x=-d / 2 + 4.4)
    for x, y in ((370, 347), (447, 343), (538, 347), (592, 347), (352, 441), (283, 252), (345, 488)):
        k.at(*px(x, y)).can(5.2, 9, "wwhite" if y < 400 else "cap")
    for x in (494, 539):  # fuses in their clips
        a, h = px(x, 488)
        k.at(a, h).box(6.4, 23, 0.8, "pcbd")
        for q in (-1, 1):
            k.box(6.0, 5, 6, "zinc", y=q * 8.6, z=0.8)
        k.at(a, h, 5).tube([(2.7, -10), (2.7, -5.4), (2.5, -5.4, "fuseglass"), (2.5, 5.4), (2.7, 5.4), (2.7, 10)], "plate", "y", 12)
    a, h = px(277, 480)  # regulator on its heat sink
    k.at(a, h).box(19, 2.4, 20, "hood", y=7)
    for i in range(6):
        k.box(1.4, 14, 20, "hood", x=-8.8 + 3.5 * i, y=-0.6)
    k.at(a + 11, h).box(4.4, 10, 15, "transistor", z=4)
    a, h = px(432, 487)
    k.at(a, h).box(12, 16, 9, "transistor", z=1)
    a, h = px(548, 585)
    k.at(a, h).box(6, 24, 16, "transistor", z=1)
    for x in lay.DINS[:2]:  # the serial sockets, seen from inside
        k.at(x - x0, b.h - 11).box(16, 20, 18, "hood")
        k.box(12, 7, 9, "cream", y=-12.6)
        k.box(12.4, 3, 1.2, "zinc", y=-11, z=9)
    for x, _ in lay.SWITCHES:
        k.at(x - x0, b.h - 6).box(12, 9, 11, "zinc", z=2)
    for x, y, n in ((350, 105, 8), (404, 105, 4), (724, 105, 8), (590, 472, 4)):
        k.at(*px(x, y)).box(3 * n if y < 400 else 8, 5 if y < 400 else 12, 8, "cream")
    a, h = px(697, 402)
    k.at(a, h).box(31, 4.6, 7, "hood")
    for i in range(12):
        k.box(1.2, 1.4, 0.2, "gold", x=(i - 5.5) * 2.5, z=7)
    a, h = px(690, 188)
    k.at(px(748, 228)[0], px(748, 228)[1]).tube([(4, 0.4), (4, 5), (3, 5.6)], "yellowcap", "z", 12)
    k.at(a, h, 0).tube([(0.6, 0.2), (0.6, 0.4)], "pin", "z", 6)
    for q in ((290, 115), (777, 118), (260, 620)):
        k.at(*px(*q)).screw(2.7, 0, 1.8)
    return [k.make("bits_board", m["bits"])]


def transformer(m, arts):
    x, y, z = lay.TRAFO
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    k.at(x, y, z)
    k.box(78, 50, 1.2, "zinc")
    k.box(39, 66, 33, "lam", z=1.2)
    k.label("trafo", 39, 66, z=34.24)
    for q in (-1, 1):
        k.box(16, 45, 25, "cream", x=q * 27.4, z=5)
        k.box(6, 34, 21, "bobbin", x=q * 32.6, z=7)
        for i in range(6):
            k.box(8, 3, 2, "bobbin", x=q * 37, y=-18 + 7.2 * i, z=21)
            k.box(1, 1, 5, "pin", x=q * 39.4, y=-18 + 7.2 * i, z=20)
        k.box(12, 60, 1.2, "zinc", x=q * 34)
        for s in (-1, 1):
            k.at(x + q * 34, y + s * 26, z + 1.2).screw(3, 0, 2)
            k.at(x, y, z)
    return [k.make("bits_trafo", m["bits"])]


def mains(m, arts):
    """Noise filter in its black box, on the plate at the right front."""
    x, y, z = lay.FILTER
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    k.at(x, y, z).box(54, 33, 26, "transistor", taper=0.6)
    k.box(46, 0.6, 15, "transistor", y=-17, z=5)
    k.at(x, y + 13, z + 26).screw(3.0, 0, 1.6)
    k.at(x - 34, y - 4, z + 14, 24).box(9, 5, 22, "cream", z=-11)
    return [k.make("bits_filter", m["bits"])]


def base_inside(m, arts):
    """Shield plate, posts, mains switch, cord grip and the ferrite ring: they stay in the base."""
    out = [geo.prism("plate", [(-112, -80), (124, -80), (152, -72), (152, -36), (92, -30), (92, 72), (56, 72), (56, 6), (-112, 6)], "z", 7.0, 8.0, m["zinc"])]
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    k.at()
    for x, y, h in ((-146, -70, 26), (146, -70, 22), (-124, 34, 28), (134, 14, 28), (-134, 84, 26), (128, 78, 24)):
        k.at(x, y, 6).tube([(5.4, 0), (5, h), (1.8, h), (1.8, h - 0.5)], "cream", "z", 14)
        for q in (0, 90):
            k.at(x, y, 6, q).box(16, 1.6, h * 0.5, "cream")
    for x, y in ((-97, -54), (-97, 80), (44, 80), (-16, -54)):
        k.at(x, y, 6).tube([(3, 0), (3, 3.8)], "cream", "z", 10)
    y0, y1 = lay.POWER[:2]
    k.at(144.5, (y0 + y1) / 2 + 2, 8).box(13, 44, 26, "transistor")  # switch and protector
    k.at(134, 84, 24).box(27, 10, 3, "zinc")
    for q in (-1, 1):
        k.at(134 + q * 9, 84, 27).screw(3, 0, 2)
    k.at(74, 58, 9)
    n = 20  # ferrite ring, its green and yellow earth wire round it
    k.tube([(7, 0), (11, 0.6), (11, 9), (7, 9.6), (5, 9), (5, 0.6)], "wwhite", "z", n)
    for i in range(7):
        k.at(74, 58, 9, 51 * i).box(9, 2.2, 11.4, "wgy", x=8, z=-0.8)
    k.at(98, 50, 9, 20).box(11, 14, 9, "cream")
    out.append(k.make("bits_base", m["bits"]))
    return out


def motors(m, arts):
    """Carriage motor, the motor that feeds the paper and the gears on the white rail and the side plates (body frame)."""
    x, s, t = 131.0, -21.5, -37.4
    out = [geo.loft("gilt", [[(x + r * c, y, t + r * d) for c, d in ring(28)] for r, y in ((20, s - 12.5), (21.4, s - 11), (21.4, s - 1), (22.4, s - 0.8), (22.4, s + 0.8), (21.4, s + 1), (21.4, s + 11), (20, s + 12.4))], m["gilt"])]
    k = Kit(arts)
    k.at(x, s, t).tube([(6, 12), (6, 13.4)], "zinc", "y", 16)
    k.tube([(5, 13.4), (5, 15.6)], "motor", "y", 14)
    k.at(x + 9, -1.6, lay.RAIL[1] - 5).tube([(9, -4), (9, 0), (7, 0), (7, 7)], "gearwhite", "y", 24)
    # drive of the ribbon: gears under the cassette
    k.at(-133, -27, -44).tube([(14, 0), (14, 4), (11, 4), (11, 5), (4, 5), (4, 11)], "hood", "z", 30)
    k.at(-147, -16, -46).tube([(9, 0), (9, 3.4), (4, 3.4), (4, 8)], "gearwhite", "z", 24)
    k.at(-139, -12, -41).box(34, 5, 9, "cream")
    # paper feed motor behind the platen
    k.at(-112, 64, -23).tube([(14, -10), (14, 10)], "zinc", "x", 24)
    k.at(-128, 64, -23).tube([(5, -3), (5, 5)], "motor", "x", 14)
    k.at(-131, 55, -20).tube([(10, -2), (10, 2)], "gearwhite", "x", 24)
    out.append(k.make("bits_motors", m["bits"]))
    return out


def ring(n):
    import math

    return [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
