"""Rear left of the IBM 3830-2: logic gate A with its boards and the CE panel, its blowers, and the wall that shows when the gate is open.

Figures LOC 2, LOC 16, INST 5, PANEL 10, PANEL 11 and the card plan INTR 007. The CE panel looks into the machine while the gate is shut: the
plan of GC22-7064-10 has it on the left side of the opened gate, LOC 16 on the pin side, and PANEL 11 has the hinge end beside the mode switch.
"""

import random

from machines.ctl_ibm3830_layout import (
    BH, BOARD_Y, BOARDS, BW, CARDS, CE, CE_KNOBS, CE_LAMPS, CE_TOGGLES, CE_Y, GATE, HINGE, WALL, Kit, ce_at, column,
)  # fmt: skip
from machines.ibm7094_kit import mark

GX0, GX1, GY0, GY1, GZ0, GZ1 = GATE
PITCH = (BW - 12) / 20


def body(k, skip=None, rich=False):
    """Frame of the gate, its boards, wiring and hinge."""
    c = "zinc"
    k.slab(GX0, GX0 + 4, GY0, GY1, GZ0, GZ1, c)
    k.slab(GX1 - 4, GX1, GY0, GY1, GZ0, GZ1, c)
    k.slab(GX0 + 4, GX1 - 4, GY0, GY1, GZ0, GZ0 + 4, c)
    k.slab(GX0 + 4, GX1 - 4, GY0, GY1, GZ1 - 4, GZ1, c)
    y = BOARD_Y
    xs = (GX0 + 4, -462 - BW / 2, -462 + BW / 2, -95 - BW / 2, -95 + BW / 2, GX1 - 4)
    zs = [GZ0 + 4]
    for z in (580, 805, 1030):
        zs += [z - BH / 2, z + BH / 2]
    for a, b in ((zs[0], zs[1]), (zs[2], zs[3]), (zs[4], zs[5]), (zs[6], 1142)):
        k.slab(xs[0], xs[5], y - 6, y + 6, a, b, c)
    for a, b in ((zs[1], zs[2]), (zs[3], zs[4]), (zs[5], zs[6])):
        for i in (0, 2, 4):
            k.slab(xs[i], xs[i + 1], y - 6, y + 6, a, b, c)
    for x in (GX0 + 40, GX1 - 26):  # laminar bus bars LB1 to LB3 at the ends
        for z in (580, 805, 1030):
            k.slab(x - 4, x + 4, y - 40, y - 6, z - 86, z + 86, "copper")
    for n, (x, z) in BOARDS.items():
        board(k, n, x, z, skip, rich)
    # 12 capacitors at the foot of the hinge end, LOC 16
    for r in range(4):
        for i in range(3):
            k.bar(GX1 + 0, GY0 + 40 + 24 * i, 500 + 24 * r, 10, GX1 - 44, GX1 - 6, "can", "x", 10)
    for z in (GZ0 + 60, GZ1 - 60):
        k.bar(GX1 - 8, GY1 + 2, z, 7, z - 26, z + 26, "steel", "z", 10)
    k.slab(GX0 + 40, GX0 + 60, GY1, GY1 + 10, 900, 1010, "steel", 2)
    looms(k)


def board(k, n, x, z, skip, rich):
    y = BOARD_Y
    if n in ("A2", "A3"):  # not used: a plain filler
        k.slab(x - BW / 2, x + BW / 2, y - 2, y + 2, z - BH / 2, z + BH / 2, "zinc2")
        for u in (-1, 1):
            for v in (-1, 1):
                k.bar(x + u * (BW / 2 - 10), y, z + v * (BH / 2 - 10), 4, y + 2, y + 5, "bright", "y", 6)
    else:
        k.slab(x - BW / 2, x + BW / 2, y - 2, y + 4, z - BH / 2, z + BH / 2, "boardback")
        pins(k, x, z)
        for v in (-1, 1):  # six cable sockets along either edge
            for i in range(6):
                u = x + (i - 2.5) * 56
                q = z + v * (BH / 2 - 10)
                k.slab(u - 19, u + 19, y + 4, y + 16, q - 6, q + 6, "black2")
        for letter, kind in CARDS[n].items():
            if (n, letter) != skip:
                card(k, n, letter, kind, rich)
    k.on((x, y + 6.4, z + BH / 2 + 8), (-1, 0, 0)).label("board_" + n, 18, 9)
    k.at(0, 0, 0)


def card(k, n, letter, kind, rich):
    """MST card on edge: board, module cans on its side, handle along the front edge."""
    x, z = column(n, letter), BOARDS[n][1]
    h, y = BH / 2 - 20, BOARD_Y + 4
    spans = {"f": ((-h, h),), "s": ((-h, -1), (1, h)), "t": ((1, h),), "b": ((-h, -1),)}[kind]
    for a, b in spans:
        k.slab(x - 0.8, x + 0.8, y, y + 74, z + a, z + b, "pcb")
        k.slab(x - 5.2, x + 5.2, y + 74, y + 80, z + a + 1, z + b - 1, "cardedge", 1)
        if not rich:  # between its neighbours only the edge shows
            continue
        m = 3 if b - a > 100 else 2
        for i in range(2):
            for j in range(m):
                v = z + a + (b - a) * (j + 0.5) / m
                k.slab(x + 0.8, x + 5, y + 14 + 28 * i, y + 34 + 28 * i, v - 11, v + 11, "module")


def pins(k, x, z):
    """Pin side: a field of wires over the back of the board."""
    rnd = random.Random(round(x * 7 + z))
    y = BOARD_Y - 2
    for i in range(20):
        u = x + (i - 9.5) * PITCH
        k.slab(u - 4.5, u + 4.5, y - 3, y, z - 82, z + 82, "brass")
    for i in range(34):
        a = x + rnd.uniform(-150, 150)
        b = x + rnd.uniform(-150, 150)
        c, d = z + rnd.uniform(-78, 78), z + rnd.uniform(-78, 78)
        q = y - 6 - rnd.random() * 5
        k.wire([(a, y - 3, c), (a, q, c), (b, q, d), (b, y - 3, d)], 0.9, "yellow" if i % 5 else "wireblue", 3)


def looms(k):
    """Flat cables between the boards, and the bundle that leaves over the hinge."""
    y = BOARD_Y + 18
    for i in range(6):
        for top in (1030, 805):
            u = -462 + (i - 2.5) * 56
            k.cord([(u, y, top - 93), (u + 3, y + 26, top - 112), (u, y, top - 132)], 5, "ribbon", 5, 3)
    for i in range(5):
        u = -95 + (i - 2.5) * 56
        k.cord([(u, y - 4, 937), (u + 6, y + 14, 915), (40 + 8 * i, y + 20, 880), (92, y + 24 + 8 * i, 780 - 30 * i), (104, y + 24 + 6 * i, 470)], 5, "ribbon", 5, 3)  # fmt: skip


def ce_box(k):
    """Housing of the CE panel with its switches and knobs; pierced cover at the rear."""
    x, z, w, h = CE
    x0, x1, z0, z1 = x - w / 2, x + w / 2, z - h / 2, z + h / 2
    k.slab(x0 - 6, x1 + 6, CE_Y, CE_Y + 3, z0, z1, "trim")
    k.slab(x0 - 6, x0 - 3, CE_Y + 3, GY1 - 6, z0, z1, "zinc")
    k.slab(x1 + 3, x1 + 6, CE_Y + 3, GY1 - 6, z0, z1, "zinc")
    k.on((x, GY1 - 3, z), (-1, 0, 0))
    k.slab(-w / 2 - 6, w / 2 + 6, -h / 2, h / 2, -3, 0, "charcoal")
    for s in (-1, 1):
        k.label("perforated", 90, 90, s * (w / 2 - 60), 0, 0.3)
    k.bolts(*((s * (w / 2 - 6), v * (h / 2 - 8)) for s in (-1, 1) for v in (-1, 1)), r=4)
    k.on((x, CE_Y - 0.4, z)).label("ce", w, h)
    for px, py, lean in CE_TOGGLES:
        u, v = ce_at(px, py)
        toggle(k, u, v, lean, 5.5)
    for px, py in CE_LAMPS.values():
        u, v = ce_at(px, py)
        k.m, keep = k.m @ k.m.Translation((u, v, 0)), k.m
        k.tube([(5.6, 0), (5.6, 2), (4.2, 2.6), (4.2, 0.6)], "steel", "z", 8)
        k.m = keep
    for px in (167, 249):  # sync hubs
        u, v = ce_at(px, 622)
        k.m, keep = k.m @ k.m.Translation((u, v, 0)), k.m
        k.tube([(5.4, 0), (5.4, 2), (3, 2.4), (3, 0.8)], "brass", "z", 8)
        k.slab(-2.4, 2.4, -2.4, 2.4, 0.5, 0.9, "black", floor=False)
        k.m = keep
    for i, (px, digit, turn) in enumerate(CE_KNOBS):
        u, v = ce_at(px, 557)
        k.m, keep = k.m @ k.m.Translation((u, v, 0)) @ k.m.Rotation(turn * 0.01745, 4, "Z"), k.m
        k.tube([(24.5, 0), (24.5, 9), (23, 10.5)], "white", "z", 22)
        k.tube([(9.5, 10.4), (9.5, 19), (8, 21)], "black2", "z", 14)
        if digit:
            k.slab(-4.6, 4.6, 13.5, 24.6, 10, 11, "black2")
            k.label(f"knob_{i}", 8, 9, 0, 18.6, 11.2)
        else:
            k.slab(-1.3, 1.3, 11, 24.6, 10, 11, "black2")
        k.m = keep
    k.at(0, 0, 0)


def toggle(k, u, v, lean, r):
    """Toggle switch in the current frame: collar and a lever that leans up (1), down (-1) or stands level (0)."""
    k.m, keep = k.m @ k.m.Translation((u, v, 0)), k.m
    k.tube([(r * 1.35, 0), (r * 1.35, 2.5), (r, 3.5), (r * 0.7, 3.5)], "steel", "z", 10)
    k.wire([(0, 0, 2), (0, lean * 7, 15), (0, lean * 9, 19)], 2.4, "bright", 7)
    k.m = keep


def ce_lamps(arts, mat):
    """One object a lamp: the lens in its ring."""
    x, z, *_ = CE
    out = []
    for n, (px, py) in CE_LAMPS.items():
        u, v = ce_at(px, py)
        k = Kit(arts, mat)
        k.on((x + u, CE_Y - 0.4, z + v)).tube([(4.1, 0.8), (4.1, 3.4), (2.6, 5.4)], "lampoff", "z", 8)
        out.append(mark(k.out("lens"), "lamp_" + n))
    return out


def blowers(k):
    """Box under the gate with its two blowers and the slope that leads the air into the gate."""
    x0, x1, y0, y1 = -640, 108, 10, 325
    k.slab(x0, x1, y0, y1, 130, 330, "zinc")
    k.ex([(y1, 330), (y1 - 40, 424), (GY0 + 10, 424), (GY0 - 20, 330)], x0, x1, "zinc")
    for x in (-462, -95):
        k.on((x, y1, 226), (-1, 0, 0))
        k.tube([(88, 0), (88, 6), (74, 8), (74, 1)], "steel", "z", 26)
        k.tube([(73, 0.4), (73, 0.6)], "void", "z", 26)
        k.blades(34, 72, 5, 14, 3, "zinc2")
        k.tube([(33, 1), (33, 8), (26, 11)], "motor", "z", 16)
        for r in (30, 45, 60, 74):
            k.ring(r, 10, 1.2, "bright", 24)
        for i in range(4):
            k.m = k.m @ k.m.Rotation(0.785 * 2, 4, "Z")
            k.wire([(26, 0, 11), (80, 0, 10)], 1.3, "bright", 4)
        k.at(0, 0, 0)
    for x in (x0 + 14, x1 - 14, (x0 + x1) / 2):
        for z in (142, 318):
            k.bar(x, 0, z, 4.5, y1, y1 + 3.5, "bright", "y", 6)


def wall(k):
    """Sheet wall behind the gate: starter cards, power resistors, terminal block TB11 and the control interface on gate 01D."""
    y = WALL
    k.slab(-470, 555, y - 2, y, 690, 1464, "zinc")
    k.slab(-595, 555, y - 2, y, 130, 690, "zinc")
    k.slab(-463, 40, y, y + 8, 760, 1090, "zinc2")
    k.slab(-463, -150, y, y + 8, 1090, 1330, "zinc2")
    # cage over the power resistors
    x0, x1, z0, z1 = -370, -210, 1030, 1300
    for i in range(9):
        z = z0 + 30 * i + 12
        k.bar(0, y + 45, z, 9, x0 + 12, x1 - 12, "resistor", "x", 8)
    for i in range(8):
        x = x0 + (x1 - x0) * i / 7
        k.slab(x - 2, x + 2, y + 78, y + 81, z0, z1, "black2")
    for i in range(10):
        z = z0 + (z1 - z0) * i / 9
        k.slab(x0 - 2, x1 + 2, y + 75, y + 78, z - 2, z + 2, "black2")
    for x in (x0 - 2, x1):
        k.slab(x, x + 2, y + 8, y + 78, z0, z1, "black2")
    for x in (-135, -390):
        starter(k, x, 905)
    k.on((92, y, 1230), (0, 0, -1), (-1, 0, 0))
    k.strip(0, 0, 0, 11, 16, 34, ("yellow", "wireblue"))
    k.at(0, 0, 0)
    for i, c in enumerate(("yellow", "red", "wireblue", "white", "cable", "yellow")):
        k.cord([(114 + 3 * i, y + 12, 1290 - 16 * i), (134 + 3 * i, y + 16, 1180), (134 + 3 * i, y + 12, 720)], 2, c, 5, 3)  # fmt: skip
    # gate 01D
    k.slab(60, 124, y + 8, y + 90, 748, 752, "zinc")
    k.slab(120, 124, y, y + 90, 752, 960, "zinc")
    for z, w in ((916, 30), (884, 30)):
        for q in (22, 62):
            k.slab(96, 120, y + q - 14, y + q + 14, z - 12, z + 12, "white", 1)
    for z in (838, 782):  # control interface: bus above, tag below
        k.slab(84, 120, y + 14, y + 84, z - 20, z + 20, "black2", 2)
        q = (912 - z) / 4  # 18 and 32: side by side on their way down through the floor
        k.cord([(84, y + 50, z), (50, y + 58, z - 20), (18 + q, y + 58, z - 130), (18 + q, y + 58, 470), (92 + q, y + 58, 330), (92 + q, y + 58, 106)], 9, "cable", 8, 4)  # fmt: skip


def starter(k, x, z):
    """Sequential starter card: two sealed relays above, two relays in sockets, S1 along one edge."""
    y = WALL + 8
    k.slab(x - 57, x + 57, y + 8, y + 10, z - 118, z + 118, "green")
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.bar(x + sx * 50, 0, z + sz * 110, 3.5, y, y + 13, "bright", "y", 6)
    for v in (90, 34):
        k.bar(0, y + 20, z + v, 9, x - 28, x + 28, "white", "x", 10)
        for s in (-1, 1):
            k.slab(x + s * 31 - 3, x + s * 31 + 3, y + 10, y + 30, z + v - 11, z + v + 11, "black2")
    for s in (-1, 1):
        k.slab(x + s * 22 - 16, x + s * 22 + 16, y + 10, y + 44, z - 42, z - 4, "black2")
        k.slab(x + s * 22 - 11, x + s * 22 + 11, y + 44, y + 58, z - 36, z - 8, "glass")
        for i in range(3):
            q = z - 62 - 20 * i
            k.slab(x + s * 14 - 7, x + s * 14 + 7, y + 10, y + 16, q - 6, q + 6, "resistor")
    k.slab(x - 57, x - 48, y + 10, y + 22, z - 70, z + 60, "phenol")


def gate(arts, mat, skip=None, rich=False):
    k = Kit(arts, mat)
    body(k, skip, rich)
    ce_box(k)
    return [mark(k.out("gate"), "door_gate")], ce_lamps(arts, mat)


PIVOT = (*HINGE, 0)
