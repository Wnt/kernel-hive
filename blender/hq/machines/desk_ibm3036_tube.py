"""Inside a display unit of the IBM 3036, own frame of desk_ibm3036_display.py. After the parts catalogue of the IBM 3277 (S126-0005, figures
6 to 8), a sister machine: tube in its bezel with four lugs, yoke, gun shield, supply of 300 to 400 volts, analog card with a shield, and two card
gates on hinges at the rear. How they are fitted into the narrower case of the 3036 is ESTIMATE."""

import math
import random

import geo
from machines import desk_ibm3036_display as display
from machines import desk_ibm3036_gates as gates
from machines.ibm7094_wire import W

G, MID = display.GLASS, display.MID


def crt(arts, mat, m):
    """The tube behind the glass, with band, lugs, yoke, shield and socket."""
    y = -G + 34
    loops = []
    for d, w, h, r in (
        (-6, 290, 218, 26),
        (0, 306, 234, 30),
        (26, 306, 234, 34),
        (44, 292, 220, 44),
        (90, 236, 178, 60),
        (140, 160, 126, 58),
        (176, 92, 84, 41),
        (200, 58, 58, 28.9),
    ):
        loops.append(geo.xz(geo.rrect(w, h, r, 4, 0, MID), y + d))
    bell = geo.loft("bell", loops, m["bell"])
    k = W(arts, mat)
    k.at()
    for s in (-1, 1):  # tension band and lugs
        k.slab(s * 153 - 1.4, s * 153 + 1.4, y + 4, y + 24, MID - 88, MID + 88, "steel")
        k.slab(-124, 124, y + 4, y + 24, MID + s * 117 - 1.4, MID + s * 117 + 1.4, "steel")
        for t in (-1, 1):
            k.slab(s * 154 - 14, s * 154 + 14, y + 6, y + 9, MID + t * 110 - 11, MID + t * 110 + 11, "steel")
            k.at(s * 160, y + 6, MID + t * 112).tube([(6, -6), (6, 0)], "bright", "y", 6)
            k.at()
    k.cord(
        [
            (-140, y + 28, MID + 114),
            (-90, y + 90, MID + 84),
            (0, y + 128, MID + 62),
            (90, y + 90, MID + 84),
            (140, y + 28, MID + 114),
        ],
        2.4,
        "braid",
        5,
        4,
    )
    k.at(0, y + 176, MID)
    k.tube([(46, -26), (52, -20), (50, -8), (38, 2), (38, 24), (44, 28), (44, 36), (32, 38)], "copper", "y", 24)
    k.tube([(48, -9), (54, -7), (54, 10), (48, 12)], "dark", "y", 24)
    k.tube([(18, 30), (18, 118)], "glassneck", "y", 16)
    k.tube([(25, 40), (25, 100), (22, 102)], "zinc", "y", 18)
    k.tube([(29, 60), (29, 70)], "bright", "y", 18)
    k.tube([(23, 112), (23, 128), (18, 130)], "black", "y", 16)
    k.at()
    for i, c in enumerate(("red", "yellow", "blue", "white", "green")):
        k.cord(
            [(-8 + 4 * i, y + 304, MID - 4), (-12 + 6 * i, y + 322, MID - 30), (-30 + 8 * i, y + 300, MID - 110)],
            1.7,
            c,
            4,
            3,
        )
    k.on((-78, y + 104, MID + 58), (-0.8, 0.6, 0), (0, 0, 1)).tube(
        [(16, -4), (16, 3), (8, 9), (5, 11)], "rubber", "z", 14
    )
    k.at().cord(
        [(-84, y + 112, MID + 60), (-110, y + 150, MID + 50), (-128, y + 190, MID - 40), (-132, y + 200, MID - 116)],
        3.0,
        "red",
        6,
        4,
    )
    return [bell, k.out("tube_parts")]


def chassis(arts, mat):
    """Upper plate with cut-outs, uprights, potentiometer behind the knob, volt distribution card, cable."""
    k = W(arts, mat)
    k.at()
    for a in (
        (-180, 180, -318, -270),
        (-180, 180, -60, -30),
        (-180, -140, -270, -60),
        (140, 180, -270, -60),
        (-20, 20, -270, -60),
    ):
        k.slab(a[0], a[1], a[2], a[3], 782, 786, "zinc")
    for s in (-1, 1):
        k.slab(s * 173 - 4, s * 173 + 4, -318, -296, 786, 960, "zinc")
        k.slab(s * 173 - 4, s * 173 + 4, -430, -296, 948, 968, "zinc")
        k.slab(s * 173 - 4, s * 173 + 4, -432, -424, 960, 1192, "zinc")
        k.slab(s * 168 - 8, s * 168 + 8, -56, -36, 786, 1120, "zinc")
    k.on((-168, -424, 1002), (-1, 0, 0)).tube([(8, 0), (8, 12), (3, 14), (3, 18)], "steel", "z", 14)
    k.at()
    k.slab(-60, 100, -262, -200, 787, 789, "pcb")
    k.on((20, -231, 789.3), (1, 0, 0), (0, 1, 0)).label("driver", 158, 60)
    k.at()
    for i in range(5):
        k.slab(-44 + 28 * i, -26 + 28 * i, -256, -246, 789, 803, "white", 1)
    k.cord([(60, -30, 800), (60, -80, 792), (40, -190, 800), (-40, -250, 806)], 6, "cable", 7, 4)
    return [k.out("chassis")]


def supply(arts, mat):
    """Supply of 300 to 400 volts: transformer and a finned box."""
    k = W(arts, mat)
    k.at()
    k.slab(-168, -66, -264, -99, 788, 796, "zinc")
    k.slab(-160, -76, -258, -174, 796, 888, "motor", 2)
    for s in (-262, -174):
        k.slab(-148, -88, s, s + 6, 810, 874, "copper", 2)
    k.slab(-160, -76, -166, -100, 796, 910, "sheet", 1)
    k.on((-118, -100, 853), (-1, 0, 0)).label("fins", 80, 108)
    k.on((-160.6, -133, 853), (0, -1, 0)).label("volts", 60, 20)
    k.at()
    for i in range(7):
        k.slab(-156 + 12 * i, -152 + 12 * i, -164, -102, 910, 932, "dark")
    for y in (-250, -110):
        k.screw(-72, y, 796, 3)
    return [k.out("supply")]


def analog(arts, mat):
    """Analog card on edge at the right, and the shield that covers it."""
    k = W(arts, mat)
    k.slab(118, 119.6, -310, -104, 800, 1040, "pcb")
    k.on((119.9, -207, 920), (0, 1, 0)).label("analog", 204, 238)
    rnd = random.Random(11)
    for i in range(9):
        y, z = -290 + 40 * (i % 5), 830 + 86 * (i // 5) + rnd.uniform(-10, 10)
        r = rnd.choice((8, 11, 14))
        k.on((119.6, y, z), (0, 1, 0)).tube(
            [(r, 0), (r, 21 + r), (r - 0.8, 22 + r)], rnd.choice(("blue", "can", "dark")), "z", 12
        )
    k.at()
    for i in range(3):
        k.slab(119.6, 134, -300 + 62 * i, -262 + 62 * i, 980, 1024, "alu", 1)
        for q in range(4):
            k.slab(134, 152, -298 + 62 * i + 9 * q, -295 + 62 * i + 9 * q, 980, 1024, "alu")
    k.slab(119.6, 136, -122, -108, 850, 990, "white", 1)
    s = W(arts, mat)
    s.slab(158, 159.4, -312, -102, 798, 1042, "zinc")
    s.slab(148, 158, -312, -102, 1040.6, 1042, "zinc")
    s.on((159.8, -190, 980), (0, 1, 0)).label("volts", 90, 26)
    for y in (-300, -114):
        for z in (812, 1028):
            s.on((159.4, y, z), (0, 1, 0)).screw(0, 0, 0, 4)
    return [k.out("analog_card")], [s.out("analog_shield")]


def card_gate(arts, mat, side):
    """One of the two gates at the rear: frame with its board outside and a row of cards inside."""
    k = W(arts, mat)
    x0, x1 = (-158, -4) if side < 0 else (4, 158)
    z0, z1 = 836, 1110
    k.at()
    for a in ((x0, x0 + 3, z0, z1), (x1 - 3, x1, z0, z1), (x0, x1, z0, z0 + 3), (x0, x1, z1 - 3, z1)):
        k.slab(a[0], a[1], -56, -30, a[2], a[3], "zinc")
    k.slab(x0 + 3, x1 - 3, -34, -31, z0 + 3, z1 - 3, "pcb")
    c, h, w = (x0 + x1) / 2, z1 - z0 - 10, x1 - x0 - 8
    u0, v0, u1, v1 = k.rects["wires"][0]
    k.on((c, -30.6, (z0 + z1) / 2), (-1, 0, 0)).quad(
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)],
        (u0, v0, u0 + (u1 - u0) * 0.4, v1),
    )
    k.at()
    n = 8
    for i in range(n):
        x = x0 + 14 + (x1 - x0 - 28) * i / (n - 1)
        for z in (z0 + 14, z0 + 146):
            u0, v0, u1, v1 = k.rects[f"card_{i % 3}"][0]
            q = k._add([(x + 0.7, -34, z), (x + 0.7, -34, z + 112), (x + 0.7, -92, z + 112), (x + 0.7, -92, z)])
            k.poly([q + 3, q + 2, q + 1, q], [(u1, v0), (u1, v1), (u0, v1), (u0, v0)])
            q = k._add([(x - 0.7, -34, z), (x - 0.7, -34, z + 112), (x - 0.7, -92, z + 112), (x - 0.7, -92, z)])
            k.poly([q, q + 1, q + 2, q + 3], "pcb")
            k.slab(x - 2, x + 2, -96, -92, z, z + 112, "foil")
    e = x0 if side < 0 else x1
    for z in (z0 + 30, z1 - 30):
        k.at(e, -30, z).tube([(4, -14), (4, 14)], "bright", "z", 8)
    return [k.out("card_gate")]


def keys_inside(arts, mat):
    """Under the rear plate of the keyboard: its card and the cable to the display."""
    k = W(arts, mat)
    a = math.radians(display.SLOPE)
    c, s = math.cos(a), math.sin(a)
    y, z = -512, 801 + (display.SEAT - 512) * math.tan(a) - 26
    k.on((0, y, z), (1, 0, 0), (0, c, s))
    k.slab(-184, 184, -48, 48, -2, 0, "pcb")
    k.label("driver", 180, 92, -92, 0, 0.3), k.label("driver", 180, 92, 92, 0, 0.3)
    for i in range(12):
        k.slab(-176 + 30 * i, -156 + 30 * i, 8, 15, 0.3, 4, "black")
    k.slab(60, 150, -44, -32, 0, 9, "white", 1)
    k.tube([(20, 0.3), (20, 9), (6, 10)], "dark", "z", 18)
    k.at()
    k.cord([(120, -486, z + 12), (120, -472, z - 10), (110, -468, 756)], 5, "cable", 6, 3)
    return [k.out("key_card")]


__all__ = ["analog", "card_gate", "chassis", "crt", "gates", "keys_inside", "supply"]
