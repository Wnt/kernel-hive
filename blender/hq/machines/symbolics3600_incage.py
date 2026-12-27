"""Card cage of the opened Symbolics 3600: guides for the free places, rear of the backplane with its pins, terminals and bus wires, the two cable
cards, the NanoFEP board, and the mains filter behind the I/O panel. The terminals of the backplane, their order and colours are those of the field
maintenance manual (PDF page 69), the places of the cards page 87, the mains parts page 64. Shapes of filter and cable cards are ESTIMATES."""

from machines import symbolics3600_layout as lay
from machines.symbolics3600_inart import BACK, slots
from machines.symbolics3600_inkit import Work
from machines.symbolics3600_rear import X, Z

B = lay.BACKPLANE
SIDE = [
    ("wblue", 1372),
    ("wviolet", 1308),
    ("wblue", 1275),
    ("wviolet", 1203),
    ("wblue", 1137),
    ("wviolet", 1075),
    ("wyellow", 1040),
    ("wgrey", 970),
]  # -2, -5.2, -12 and +12 volts
FOOT = [193.0 - 25.2 * i for i in range(16)]  # +5 volts and ground by turns


def cage(m, arts):
    """Goes with the frame: guides of the free places, filter, breaker and leads of the mains."""
    s = Work(arts)
    used = set(lay.CARDS.values())
    for x in slots():
        if x in used:
            continue
        for z in (lay.CARD_Z[1] + 5, lay.CARD_Z[0] - 9):
            s.block(x - 4, x + 4, lay.Y0 + 24, 40, z, z + 4, "black2")
    for x in slots():  # groove of every guide
        z = lay.CARD_Z[0] - 5
        s.block(x - 1.4, x + 1.4, lay.Y0 + 24, 40, z, z + 0.15, "void")
        for y in (lay.Y0 + 30, -120, 32):
            s.block(x - 5, x + 5, y - 4, y + 4, z - 6, z - 0.5, "black2")
    for s_, x in ((1, lay.CAGE[0] + 2), (-1, lay.CAGE[1] - 2)):  # screws of the side plates
        for y in (-330, -140, 40):
            for z in (930, 1160, 1390):
                s.hex(x, y, z, 4, 2 * s_, "x")
    # filter, then breaker, lamp and inlet behind the panel
    a, b, c, d, e, f = -205.0, -78.0, 332.0, 396.0, 196.0, 268.0
    s.block(a, b, c, d, e, f, "sheet")
    s.block(a - 14, b + 14, d - 1.6, d, e + 14, f - 14, "sheet")
    old = s.frame((1, 0, 0), (0, 0, 1), (a + 63, c, 232))
    s.label("tag", 60, 34, 0, 0, 0.2)
    s.m = old
    for x in (a + 6, b - 6):
        for i in range(3):
            s.block(x - 4, x + 4, c - 9, c, e + 14 + 20 * i, e + 20 + 20 * i, "gold")
    x, z = X(838), Z(1183)
    s.block(x - 18, x + 18, 384, 411, z - 24, z + 24, "black2")
    s.rod(X(654), 0, Z(1182), 6, 386, 411, "white", "y", 12)
    s.rod(X(401), 0, z, 26, 384, 396, "black2", "y", 20)
    for i, col in enumerate(("cable", "wwhite", "wgreen")):
        s.cord(
            [
                (b - 6, c - 9, e + 17 + 20 * i),
                (b + 20, c - 16, e + 12 + 14 * i),
                (b + 30, 350, 176),
                (X(401) - 10 + 8 * i, 372, 172 + 2 * i),
                (X(401) - 8 + 8 * i, 385, z - 14),
            ],
            2.4,
            col,
            6,
            5,
        )
        s.cord(
            [
                (a + 6, c - 9, e + 17 + 20 * i),
                (a - 8, c - 22, e + 12 + 16 * i),
                (a + 6, c - 40, 186),
                (-90, 296, 178 + 3 * i),
            ],
            2.4,
            col,
            6,
            5,
        )
    signals(s)
    for x in (-1, 1):  # punched holes of the walls
        for y in (-376, 376):
            for i in range(12):
                a, b = sorted((x * 270.7, x * 270.9))
                s.block(a, b, y - 4, y + 4, 230 + 99 * i, 238 + 99 * i, "void")
    s.block(-92, -60, 284, 304, 168, 190, "black")
    return [s.make("cage_inside", m["inside"], 40)]


def signals(s):
    """Flat cables from the sockets of the I/O panel, folded upwards beside the rear opening, their plugs hung up ready for the cable cards."""
    for side, x, rows, n in ((-1, X(1539), (347, 377, 406), 32), (1, X(427), (347, 377), 47)):
        for i, z in enumerate(rows):
            y, w, top = 393 - 2.2 * i, n * 0.8, 1010 - 62 * i
            s.block(x - w / 2 - 6, x + w / 2 + 6, 395, 411, z - 5, z + 5, "black2")
            e = side * 262
            s.ribbon([(x, 396, z - w / 2), (x + side * 20, y, z - w / 2), (e, y, z - w / 2)], (0, 0, w))
            s.ribbon([(e, y - 0.8, z - w / 2), (e, y - 0.8, 700), (e, y - 0.8, top)], (-side * w, 0, 0))
            a, b = sorted((e, e - side * w))
            s.block(a - 2, b + 2, y - 8, y + 1, top, top + 12, "black2")
            s.block(a, b, y - 7, y, top + 12, top + 12.2, "gold")
        for z in (560, 860):  # clips
            a, b = sorted((side * 270, side * (262 - n * 0.8 - 4)))
            s.block(a, b, 384, 386, z, z + 14, "white")
            s.block(a, b, 394.6, 396, z, z + 14, "white")


def back(m, arts):
    """Rear of the backplane."""
    s = Work(arts)
    x0, x1, z0, z1 = BACK
    old = s.frame((-1, 0, 0), (0, 0, 1), (x1, B + 3.1, z0))
    s.quad([(0, 0, 0), (x1 - x0, 0, 0), (x1 - x0, z1 - z0, 0), (0, z1 - z0, 0)], "back")
    for x in slots():
        for a, b in lay.DINS:
            s.box(8.4, b - a - 6, 6, "dark", x1 - x, (a + b) / 2 - z0, 0, "comb")
    s.block(12, x1 - x0 - 12, 1152 - z0, 1165 - z0, 0, 4, "maroon")  # stiffening bar, as at the front
    for i in range(9):
        s.screws((20 + 47.5 * i, 1158.5 - z0, 4), r=3)
    s.m = old
    y = B + 3
    for i, (col, z) in enumerate(SIDE):
        terminal(s, 193, y, z)
        x = 200 + 2.2 * ("wviolet", "wblue", "wyellow", "wgrey").index(col) - 1
        s.cord(
            [(193, y + 12, z), (198, y + 17, z - 1), (x, y + 19, z - 12), (x, y + 19, 900), (x - 3, y + 21, 872)],
            2.1,
            col,
            5,
            3,
        )
    for i, x in enumerate(FOOT):
        terminal(s, x, y, 923)
        col, z = ("wwhite", 890) if i % 2 == 0 else ("cable", 876)
        s.cord([(x, y + 12, 920), (x, y + 17, 908), (x, y + 13, z)], 2.3, col, 5, 3)
    s.cord([(FOOT[0], y + 12, 890), (40, y + 11, 888), (FOOT[-1] - 6, y + 12, 890)], 4.2, "wwhite", 8, 6)
    s.cord([(FOOT[0], y + 12, 876), (40, y + 11, 874), (FOOT[-1] - 6, y + 12, 876)], 4.2, "cable", 8, 6)
    for x in (150, 60, -40, -130):
        s.block(x - 2.5, x + 2.5, y + 6, y + 18, 870, 896, "cream")
    for z in (1340, 1170, 1000):
        s.block(197, 208, y + 15, y + 23, z - 2.5, z + 2.5, "cream")
    return [s.make("backplane_rear", m["inside"], 40)]


def terminal(s, x, y, z):
    """Screw terminal soldered to the board."""
    s.block(x - 6.5, x + 6.5, y, y + 9, z - 6.5, z + 6.5, "sheet")
    s.rod(x, 0, z, 4.4, y + 9, y + 11.4, "gold", "y", 8)
    s.rod(x, 0, z, 5.4, y + 11.4, y + 12.8, "tin", "y", 8)


def paddle(m, arts, which):
    """Card on the rear pins of the backplane whose flat cables run on to the sockets of the I/O panel and to the drives: 0 = I/O, 1 = front end."""
    s = Work(arts)
    x = (lay.CARDS["io"], lay.CARDS["fe"])[which]
    a, b = ((1048, 1262), (944, 1140))[which]
    y, h = B + 24.0, b - a
    old = s.frame((-1, 0, 0), (0, 0, 1), (x + 16, y, a))
    s.box(32, h, 1.6, "board", 16, h / 2, -1.6, floor=True)
    for c, d in lay.DINS:
        if c >= a and d <= b + 1:
            s.block(10, 22, c - a + 1, d - a - 1, -14, -1.6, "white")
    n = 3 if which else 4
    for i in range(n):
        v = h * (i + 0.5) / n
        s.p_hdr(12, v, 10, h / n - 12, "dark", 10)
        for q in (-12, 12):
            s.box(6.8, 19.4, 3.8, "chip", 26, v + q, 0.3, "t_dipv", 0.3)
    s.m = old
    return [s.make("paddle", m["inside"], 40)]


def nanofep(m, arts):
    """The small computer behind the front panel; 8749 with a window, plugs and logic. Layout ESTIMATE."""
    s = Work(arts)
    y = lay.RECESS_Y + 26.0
    x0, x1, z0 = 20.0, 226.0, 1540.0
    s.put_board("nano", (-1, 0, 0), (0, 0, 1), (x1, y, z0))
    for x in (x0 + 6, x1 - 6):  # legs forward to the panel, clear of the keys
        for z in (z0 + 5, z0 + 81):
            s.rod(x, 0, z, 2.6, y - 20.2, y - 1.6, "bright", "y", 8)
    s.loom(
        [(40, y + 9, 1552), (42, y + 34, 1548), (74, y + 58, 1544), (128, y + 62, 1542), (166, y + 56, 1542)],
        ["worange", "wbrown", "wgreen", "wred", "cable"],
        1.4,
        2.9,
        (0, 0.6, 1),
    )
    s.box(16, 24, 11, "white", 174, y + 56, 1536)
    return [s.make("nano_board", m["inside"], 40)]
