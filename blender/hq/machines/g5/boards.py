"""Boards of the Power Mac G5 as solids: logic board, memory, graphics card, processors with their heat sinks, modem.

Frame of `g5_layout`: looking into the open side, x from the front to the rear, y up, z towards the viewer.
"""

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.g5 import layout as lay
from machines.g5.units import harness
from machines.o2.boards import picture, plate

Z = lay.FACE
on = lay.on


def materials(a):
    m = {"ink": pl.material("g5ink", "#ffffff", 0.5, tex=f"{a}/g5_inside.png", shine=f"{a}/g5_inside_mr.png")}
    m["print"] = m["ink"]
    m["zinc"] = pl.material("g5zinc", "#c2c6c4", 0.36, 0.62, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["alu"] = pl.material("g5alu", "#cfd1d2", 0.36, 0.7, grain=a, normal=0.04)
    m["fin"] = pl.material("g5fin", "#b4b6b8", 0.32, 0.85)
    m["fan"] = pl.material("g5fan", "#87909c", 0.42, grain=a, normal=0.15)  # blue-grey moulded frames
    m["pale"] = pl.material("g5pale", "#a7adb6", 0.4, grain=a, normal=0.1)
    m["bay"] = pl.material("g5bay", "#1b1d20", 0.5, grain=a, normal=0.4)
    m["side"] = pl.material("g5side", "#969aa2", 0.34, 0.3)
    return m


def cans(k, f, table):
    """Aluminium capacitors: the printed top sits on a turned can."""
    for px, py, r in table:
        x, y = lay.page(px, py)
        tall = 10 if r > 4 else 7.6 if r > 3 else 5.6
        k.at(*f.b.place(x, y), f.z)
        k.tube([(r, 1), (r, tall - 1.6), (r * 0.93, tall - 1.2), (r, tall - 0.8), (r, tall - 0.02)], "silver", n=16)
        k.box(2 * r + 0.6, 2 * r + 0.6, 1.2, "chip")
        k.at()
        q, e = r * 0.96, r * 0.7
        pts = [(q, 0), (e, -e), (0, -q), (-e, -e), (-q, 0), (-e, e), (0, q), (e, e)]
        f.quad([(x + a, y + b, tall) for a, b in pts], [(x + a, y + b) for a, b in pts])


def logic_board(m, arts):
    f, u = ib.Face(arts, lay.MAIN, "main"), ib.Face(arts, lay.MAIN, "g5blue", True)
    k = f.k
    (w, h), (sx, sy) = lay.MAIN.size, lay.STEP
    # upper corners rounded like the opening it comes out of
    out = [plate(f, m, u, [(0, 14), (0, sy), (sx, sy), (sx, h - 5), (sx + 5, h), (w, h), (w, 14), (w - 4, 5), (w - 14, 0), (14, 0), (4, 5)])]
    f.smalls("g5_main")
    f.parts(lay.PARTS)
    cans(k, f, lay.CANS)
    # memory sockets
    xa, xb = (on(q, 0)[0] for q in lay.DIMM_X)
    cx, ln = (xa + xb) / 2, xb - xa
    for bank in lay.BANKS:
        for py in bank:
            y = on(0, py)[1]
            for s in (-1, 1):
                k.box(ln, 2.3, 10.4, "header", cx, y + s * 2.1, Z)
                x = cx + s * (ln / 2 + 2.6)
                k.box(6, 6.6, 17, "header", x, y, Z, taper=0.4)
                k.box(4.6, 5, 7, "header", x + s * 3.6, y, Z + 13)
            k.box(ln, 2.2, 3, "black", cx, y, Z)
            k.box(1.8, 3, 10.4, "header", cx - 6.6, y, Z)
    # PCI-X sockets and the one for the graphics card
    xa, xb = (on(q, 0)[0] for q in lay.PCI_X)
    for py in lay.PCI:
        y = on(0, py)[1]
        for s in (-1, 1):
            k.box(xb - xa, 2.8, 14.6, "slotbrown", (xa + xb) / 2, y + s * 2.6, Z)
            for i in range(52):
                k.box(1.0, 0.7, 0.05, "tan", xa + 5 + i * (xb - xa - 10) / 51, y + s * 3.2, Z + 14.6)
        k.box(xb - xa, 2.6, 3, "black", (xa + xb) / 2, y, Z)
        for x in (xa + 1, on(1222, 0)[0], on(1402, 0)[0], xb - 1):
            k.box(2.2, 7.9, 14.6, "slotbrown", x, y, Z)
    xa, xb, py = on(lay.AGP[0], 0)[0], on(lay.AGP[1], 0)[0], lay.AGP[2]
    y = on(0, py)[1]
    for s in (-1, 1):
        k.box(xb - xa, 2.7, 13.6, "slotbrown", (xa + xb) / 2, y + s * 2.6, Z)
    k.box(xb - xa, 2.6, 3, "black", (xa + xb) / 2, y, Z)
    k.box(12, 9, 12, "header", *on(1450, 616), Z)
    # lithium cell lying in its holder
    x, y = on(*lay.CELL)
    k.box(35, 16.6, 4, "slotbrown", x, y, Z)
    for s in (-1, 1):
        k.box(4, 16.6, 13, "slotbrown", x + s * 15.6, y, Z)
    k.at(x - 13, y, Z + 9.6, ry=90)
    k.tube([(7, 0), (7, 17), (7, 17)], "cellgreen", n=22)
    k.tube([(7, 17), (7, 25), (5, 25.4), (0, 25.4)], "pale", n=22)
    k.at()
    # coils: a flat yellow core with three turns
    for px, py, n in lay.COILS:
        x, y = on(px, py)
        k.box(8.6, n, 8, "coilyellow", x, y, Z + 3)
        for s in (-1, 0, 1):
            for e in (-0.8, 0.8):
                v = y + s * (n / 2 - 2.2) + e
                q = [(x - 5.2, v, Z + 1), (x - 5.6, v, Z + 10.6), (x - 3.6, v + 0.3, Z + 12.4), (x + 3.6, v + 0.6, Z + 12.4), (x + 5.6, v + 0.8, Z + 10.6), (x + 5.2, v + 0.8, Z + 1)]  # fmt: skip
                k.wire(q, 0.8, "coppery", 6)
    # where the processors plug in
    for q in lay.MEZZ:
        x, y = on(*q)
        k.box(14.6, 38, 9, "contact", x, y, Z)
        k.box(4, 41, 6, "contact", x, y, Z)
        picture(k, "contacts", (x - 7.2, y - 18.8, Z + 9), (14.4, 0, 0), (0, 37.6, 0), 0.04)
    for q in lay.POSTS:
        k.at(*on(*q), Z)
        k.tube([(3.6, 0), (3.6, POST)], "silver", n=6)
        k.tube([(1.7, POST), (1.7, POST + 0.05)], "chip", n=10)
    k.at()
    # sockets behind the rear panel, on the edge of the board
    for y, d, tall, c in ((275, 9, 11, "silver"), (264, 9, 11, "silver"), (248, 12, 11, "header"), (231, 12, 11, "header"), (216, 12, 13, "header"), (202, 12, 13, "header"), (188, 9, 15, "tin"), (177, 9, 15, "tin"),
                          (165, 12, 14, "tin"), (150.6, 13, 14, "tin"), (132, 17, 16, "tin")):  # fmt: skip
        k.box(16, d, tall, c, 193.5, y - 0.4, Z)
    # power: the big plug at the foot and its bundle, which goes under the board to the supply
    x, y = on(*lay.BELLOWS)
    k.box(37, 13, 13, "plug", x, y, Z)
    k.box(5, 7, 3, "plug", x, y + 4, Z + 13)
    x, y = on(766, 1083)
    k.box(60, 13, 15, "header", x, y + 5, Z)
    k.box(5, 9, 2.4, "pale", x + 2, y + 8, Z + 15)
    x, y = on(543, 1083)
    k.box(26, 13, 12, "header", x, y + 4, Z)
    harness(k)
    return [*out, f.make(m)]


POST = 21.0


def memory(m, arts, bank, i):
    k = ib.loose(arts)
    y = on(0, lay.BANKS[bank][i])[1]
    w, h = lay.DIMM
    cx, z = (on(lay.DIMM_X[0], 0)[0] + on(lay.DIMM_X[1], 0)[0]) / 2, Z + 3.4
    x0 = cx - w / 2
    k.box(w, 1.2, h, "g5green", cx, y, z, floor=True)
    for s in (-1, 1):
        o, u = ((x0, y - 0.6, z), (w, 0, 0)) if s < 0 else ((x0 + w, y + 0.6, z), (-w, 0, 0))
        picture(k, "dimm", o, u, (0, 0, h), 0.02)
        for c in range(8):
            t = 13 + c * 13.2 + (8 if c > 3 else 0)
            x = x0 + t if s < 0 else x0 + w - t
            k.box(10.2, 1.1, 18, "chip", x, y + s * 1.15, z + h - 22, floor=True)
            part = ((t - 5.1) / w, (h - 22) / h, (t + 5.1) / w, (h - 4) / h)
            picture(k, "dimm", (x + s * 5.1, y + s * 1.7, z + h - 22), (-s * 10.2, 0, 0), (0, 0, 18), 0.02, part)
    return [k.make("bits", m["print"])]


def graphics_card(m, arts):
    """The card lies flat, parts upwards, over the divider."""
    k = ib.loose(arts)
    w, d = lay.CARD.size
    x1, y, z0 = 206.0, 303.6, Z + 5
    # page x runs from the bracket to the front, page y from the free edge to the fingers
    k.box(w, 1.6, d, "cardred", x1 - w / 2, y - 1.6, z0, floor=True)
    picture(k, "card", (x1, y, z0), (-w, 0, 0), (0, 0, d), 0.02)
    picture(k, "card", (x1 - w, y - 1.6, z0), (w, 0, 0), (0, 0, d), 0.02, (0, 0.12, 1, 0.99))
    for px, py, a, b, tall, *_ in lay.CARD_PARTS[1:]:
        x, z = x1 - px, z0 + d - py
        k.box(a, tall, b, "chip", x, y + tall / 2, z - b / 2, floor=True)
        part = ((px - a / 2) / w, 1 - (py + b / 2) / d, (px + a / 2) / w, 1 - (py - b / 2) / d)
        picture(k, "card", (x + a / 2, y + tall, z - b / 2), (-a, 0, 0), (0, 0, b), 0.02, part)
    for px, py, r in lay.CARD_CANS:
        k.at(x1 - px, y, z0 + d - py, rx=-90)
        k.tube([(r + 0.3, 0), (r + 0.3, 1), (r, 1), (r, 8), (r * 0.93, 8.4), (r, 8.8), (r, 10), (r * 0.8, 10.2), (0, 10.2)], "silver", n=16)  # fmt: skip
    k.at()
    # black heat sink on the graphics chip
    cx, cz = x1 - 58, z0 + d - 50
    k.box(58, 3, 56, "header", cx, y + 4.4, cz - 28, floor=True)
    for i in range(15):
        k.box(1.4, 10, 54, "header", cx + (i - 7) * 3.9, y + 10.8, cz - 27, floor=True)
    # sockets behind the bracket
    for px, a in ((24, 40), (72, 30)):
        k.box(12, 9, a, "tin", x1 - 4, y + 4.6, z0 + d - px - a / 2, floor=True)
    return [k.make("bits", m["print"])]


# --- processors ---------------------------------------------------------------------------

SINK = (-10.6, 138.4)  # front and rear of the fins
MIDDLE = (155.0, 244.0)  # height of the two processors
BASE = Z + POST  # where the base plate rests on the posts
TOP = 80.0


def processor(m, arts, i):
    """One processor: board, base plate, 30 aluminium fins on four heat pipes, and the smaller sink of its regulator."""
    k = ib.loose(arts)
    y = MIDDLE[i]
    x0, x1 = SINK
    h = 87.0
    out = [geo.box("base", (164, h - 2, 5), (84, y, BASE), m["fin"], 0.4, 1)]
    # board under the base: contacts to the left
    k.box(150, 88, 1.6, "g5green", 86, y, BASE - 7, floor=True)
    picture(k, "cpu", (11, y + 44, BASE - 7), (150, 0, 0), (0, -88, 0), 0.03)
    k.box(14, 37, 4.6, "contact", 20.6, y, BASE - 11.8, floor=True)
    for s in (-1, 1):
        k.box(26, 34, 1.4, "coppery", 132, y + s * 21, BASE - 8.4, floor=True)
        for j in range(12):
            k.box(1.8, 9, 1.6, "tant", 63 + j * 3.6, y + s * 22.6, BASE - 8.6, floor=True)
        for x in (15, 57, 115, 153):
            k.at(x, y + s * 38, BASE - 7)
            k.tube([(3.6, 0), (3.6, 7)], "silver", n=10)
        k.at()
    # fins lie across the pipes, notched where the screwdriver goes in
    a, b = y - h / 2, y + h / 2
    pts = [(x0, a), (20, a), (20, a + 9), (23, a + 12), (29, a + 12), (32, a + 9), (32, a), (x1, a), (x1, b), (32, b), (32, b - 9), (29, b - 12), (23, b - 12), (20, b - 9), (20, b), (x0, b)]  # fmt: skip
    n = 30
    for j in range(n):
        z = BASE + 9 + j * (TOP - BASE - 10) / (n - 1)
        out.append(geo.prism("fin", pts, "z", z - 0.45, z + 0.45, m["fin"]))
    for x in (46, 62, 92, 108):
        k.at(x, y + (8 if x in (46, 92) else -8), BASE + 4)
        k.tube([(4, 0), (4, TOP - BASE - 3), (3, TOP - BASE - 1.2), (0, TOP - BASE - 1)], "coppery", n=14)
    k.at()
    # regulator's sink, lower and narrower
    for j in range(17):
        k.box(26, 1.2, 104, "finalu", 152.6, y + (j - 8) * 4.3, BASE + 5, floor=True)
    k.box(27.4, 73, 1.4, "alloy", 152.6, y, BASE + 109, floor=True)
    picture(k, "warning", (70, y - 34, TOP + 0.02), (32, 0, 0), (0, 14, 0), 0.03)
    return [*out, k.make("bits", m["print"])]


def cap(m, arts):
    """The cover that carries the name: one piece over both heat sinks."""
    k = ib.loose(arts)
    x0, x1, y0, y1 = SINK[0] - 1, SINK[1] + 1.4, 111.0, 288.6
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    out = [geo.box("cap", (w, h, 1.6), (cx, cy, TOP + 4.4), m["alu"], 0.5, 1)]
    for s in (-1, 1):
        out.append(geo.box("cap", (w, 1.2, 9), (cx, cy + s * (h / 2 - 0.6), TOP - 3.6), m["alu"], 0, 1))
        out.append(geo.box("cap", (1.2, h, 9), (cx + s * (w / 2 - 0.6), cy, TOP - 3.6), m["alu"], 0, 1))
    e = 0.6
    picture(k, "cap", (x0 + e, y0 + e, TOP + 6), (w - 2 * e, 0, 0), (0, h - 2 * e, 0), 0.04)
    return [*out, k.make("bits", m["print"])]


def modem(m, arts):
    k = ib.loose(arts)
    x, y = on(523, 520)
    w, h = lay.MODEM.size
    z = Z + 8
    k.box(w, h, 1.4, "g5green", x, y, z - 1.4, floor=True)
    picture(k, "modem", (x - w / 2, y - h / 2, z), (w, 0, 0), (0, h, 0), 0.03)
    k.box(40, 22, 2, "header", x + 1, y, z - 4, floor=True)
    for sx, sy in ((-1, -1), (1, 1)):
        ib.screw(k, x + sx * (w / 2 - 4), y + sy * (h / 2 - 4), z, 2.8, 1.8)
    k.box(11, 9, 9, "pale", x - w / 2 - 6, y + h / 2 - 4, z - 6)
    # the wireless card stands beside it in its guide
    k.box(17, 22, 5, "tin", x + w / 2 - 12, y + 1, z)
    k.box(9, 18, 0.05, "white", x + w / 2 - 9, y - 1, z + 5)
    return [k.make("bits", m["print"])]
