"""PDP-11/70, opened: modules, card cage, wire side and slides of the processor drawer. Frame and places as in
layout.py; boards are built in a frame of their own: X from the handles to the contacts, Y up the board
(row F to row A), Z out of the component side."""

import math

from machines.pdp1170_racks import layout as lay
from machines.vax780_racks import boards as vax780_boards

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

W, H = lay.BOARD


class Kit(vax780_boards.Kit):
    def face_x(self, name, x, y0, y1, z0, z1, right=False):
        """Picture on a plane of constant x: read from the left (x-), or from the right."""
        p = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
        self.quad([p[1], p[0], p[3], p[2]] if right else p, name)

    def face_y(self, name, y, x0, x1, z0, z1, rear=False):
        p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        self.quad([p[1], p[0], p[3], p[2]] if rear else p, name)

    def board_face(self, name):
        """Component side of a hex board; the picture lies on its side in the sheet."""
        n = self._add([(0, 0, 0.95), (W, 0, 0.95), (W, H, 0.95), (0, H, 0.95)])
        u0, v0, u1, v1 = self.rects[name][0]
        self.poly([n, n + 1, n + 2, n + 3], [(u1, v0), (u1, v1), (u0, v1), (u0, v0)])

    def screw_x(self, x, y, z, r=4.0, side=-1, col="screw"):
        """Pan head on a face that looks along x."""
        n = self._add(
            [
                (x + side * d, y + q * r * math.cos(a), z + q * r * math.sin(a))
                for d, q in ((0, 1), (1.6, 0.8))
                for a in (math.tau * i / 8 for i in range(8))
            ]
        )
        for i in range(8):
            j = (i + 1) % 8
            q = [n + i, n + j, n + 8 + j, n + 8 + i]
            self.poly(q if side > 0 else q[::-1], col)
        self.poly([n + 8 + (i if side > 0 else 7 - i) for i in range(8)], col)

    def rod(self, at, prof, col, axis="y", n=8):
        keep = self.m
        self.m = keep @ Matrix.Translation(at)
        self.tube(prof, col, axis, n)
        self.m = keep


def cpu_slot(k, n, out=0.0):
    k.m = Matrix(((1, 0, 0, lay.CARD_X), (0, 0, -1, lay.slot(n)), (0, 1, 0, lay.CARD_Z), (0, 0, 0, 1)))
    return k


def mj_slot(k, n):
    k.m = Matrix(
        (
            (0, 0, 1, lay.MJ_SLOT1 + lay.PITCH * (n - 1)),
            (0, 1, 0, lay.MJ_CARD[0]),
            (-1, 0, 0, lay.MJ_CARD[1]),
            (0, 0, 0, 1),
        )
    )
    return k


def rest(k):
    k.m = Matrix.Identity(4)
    return k


# --- modules ----------------------------------------------------------------------------------------------------------


def lever(k, up):
    """Bent ejector: flat along the edge bar, a jog to the side, then straight; its tip lies over the drilled rail."""
    s, o = (1, H) if up else (-1, 0)
    ys, zs = [o + s * d for d in (-46, -20, -12, 13)], [-3.4, -3.4, 0, 0]
    xs = [(-15, -4), (-16, -5), (-20, -12), (-27, -23)]
    n = k._add(
        [
            (x[i], y, z + c)
            for x, y, z in zip(xs, ys, zs, strict=True)
            for c, i in ((-1.2, 0), (1.2, 0), (1.2, 1), (-1.2, 1))
        ]
    )
    for i in range(3):
        for j in range(4):
            q = [n + 4 * i + j, n + 4 * i + (j + 1) % 4, n + 4 * i + 4 + (j + 1) % 4, n + 4 * i + 4 + j]
            k.poly(q[::-1] if up else q, "lever")
    q = [n + 12 + i for i in range(4)]
    k.poly(q[::-1] if up else q, "lever")
    a, b = sorted((o - s * 46, o - s * 20))
    k.bar(-13, -2, a, b, -2.2, 3.2, "zincbar")  # the block it turns in


def hexboard(k, rng, tabs="high", detail=True, sheet="card"):
    k.bar(0, W - lay.MID, 0, H, -0.8, 0.8, sheet)
    k.bar(W - lay.MID, W, 3, H - 3, -0.7, 0.7, "gold", "x-")
    k.bar(-8, 0.5, 12, H - 12, -1.8, 1.8, "zincbar", "x+")
    for t in lay.TABS[tabs]:
        k.bar(-13, -2, t - 2, t + 2, -4.4, 8.0, "zincbar", "x+")
    lever(k, True)
    lever(k, False)
    if detail:  # what shows between two edges: ends of the first chips, orange capacitors
        y = rng.uniform(14, 26)
        while y < H - 30:
            a = rng.choice((9, 12, 30))
            k.bar(a, a + 7, y, y + 19.5, 0.8, 5, "chip", "z- x+")
            if rng.random() < 0.45:
                k.bar(6, 11, y + 23, y + 26, 0.8, 4.4, "orange", "z- x+")
            y += 32


def handles(k, y0, n, col, number=""):
    """Moulded handles of a flip-chip module, one a row: a narrow stem with a wide, sloping grip."""
    for i in range(n):
        y = y0 + lay.ROW * i
        k.bar(-9, 3, y + 3, y + lay.ROW - 4, -2.6, 2.6, col)
        c = y + lay.ROW * 0.52
        p = [(-9, c - 14), (-15, c - 13), (-19, c + 1), (-13, c + 2), (-13, c + 14), (-9, c + 14)]
        a = k._add([(x, q, -5.4) for x, q in p])
        b = k._add([(x, q, 7.0) for x, q in p])
        for j in range(6):
            t = (j + 1) % 6
            k.poly([b + j, b + t, a + t, a + j], col + "dark" if j == 2 else col)
        k.poly([a + j for j in range(6)], col)
        k.poly([b + j for j in reversed(range(6))], col)
        if number and i == n - 1:
            d = 0.15
            k.quad(
                [(-15.0 - d, c - 13, -5.0), (-15.0 - d, c - 13, 6.6), (-19 - d, c + 1, 6.6), (-19 - d, c + 1, -5.0)],
                "n_" + number,
            )


def short(k, item, rng):
    _, low, high, col, number = item
    a = "FEDCBA".index(low)
    n = "FEDCBA".index(high) - a + 1
    y0, y1 = a * lay.ROW + 1, (a + n) * lay.ROW - 1
    grant = col == "green"
    k.bar(0, W - lay.MID, y0, y1, -0.8, 0.8, "cream" if grant else "card")
    k.bar(W - lay.MID, W, y0 + 2, y1 - 2, -0.7, 0.7, "gold", "x-")
    handles(k, y0 - 1, n, col, number)
    y = y0 + 8
    while not grant and y < y1 - 24:
        k.bar(9, 16, y, y + 19.5, 0.8, 5, "chip", "z- x+")
        k.bar(30, 37, y, y + 19.5, 0.8, 5, "chip", "z- x+")
        y += 30


def dip(k, x, y, ln=19.5, wide=6.6, col="chip", h=3.4):
    """Chip lying along Y with its legs as one picture a side."""
    k.bar(x - wide / 2, x + wide / 2, y - ln / 2, y + ln / 2, 1.4, 1.4 + h, col, "z-")
    for s in (-1, 1):
        a, b = x + s * (wide / 2 + 0.05), x + s * (wide / 2 + 0.9)
        p = [(b, y - ln / 2, 0.8), (b, y + ln / 2, 0.8), (a, y + ln / 2, 3.2), (a, y - ln / 2, 3.2)]
        k.quad(p if s > 0 else [p[1], p[0], p[3], p[2]], "legs")


def disk_board(k, rng):
    """M7762, every part where the squared photo has it."""
    hexboard(k, rng, "mid", False)
    k.board_face("rl11")
    at = lay.rl11
    for p in lay.DIPS:
        dip(k, *at(*p))
    for p in lay.SMALL:
        dip(k, *at(*p), 9.6)
    for x, y, w in lay.WIDE:
        dip(k, *at(x, y), 31.0, w / 787 * W)
    for p in lay.WHITE:
        dip(k, *at(*p), col="guidew")
    x, y = at(*lay.CRYSTAL)
    k.bar(x - 6.4, x + 6.4, y - 10.2, y + 10.2, 0.9, 6.2, "steel", "z-")
    x, y = at(*lay.SOCKET)
    k.bar(x - 6, x + 6, y - 12.5, y + 12.5, 0.9, 4.4, "cream", "z-")
    k.bar(x - 3.6, x + 3.6, y - 11, y + 11, 4.4, 8.4, "bluecap", "z-")
    x, y = at(*lay.HEADER)
    k.bar(x - 12, x + 12, y - 35, y + 35, 0.9, 4, "bluecap", "z-")
    k.bar(x - 12, x - 9, y - 35, y + 35, 4, 13, "bluecap", "z-")
    k.bar(x + 4, x + 12, y - 35, y + 35, 4, 13, "bluecap", "z-")
    for s in (-1, 1):
        k.bar(x - 9, x + 4, y + s * 33 - 2, y + s * 33 + 2, 4, 13, "bluecap", "z-")
    k.quad([(x - 9, y - 31, 4.1), (x + 4, y - 31, 4.1), (x + 4, y + 31, 4.1), (x - 9, y + 31, 4.1)], "pins")
    for p in lay.BLUECAPS:
        x, y = at(*p)
        k.rod((x, y, 3.6), [(2.0, -7), (2.7, -6.2), (2.7, 6.2), (2.0, 7)], "bluecap", "y", 10)
    for px, py, col in lay.BLOCKS:
        x, y = at(px, py)
        k.bar(x - 2.9, x + 2.9, y - 11.5, y + 11.5, 1, 7, col, "z-")
    for px, py, r in lay.CANS:
        x, y = at(px, py)
        k.rod((x, y, 0.9), [(r + 0.8, 0.4), (r + 0.8, 1.2), (r, 1.4), (r, 5.6), (r - 0.6, 6.2)], "steel", "z", 12)
    for p in lay.RESISTORS:
        x, y = at(*p)
        k.rod((x, y, 2.2), [(0.8, -3.1), (1.2, -2.6), (1.2, 2.6), (0.8, 3.1)], "resistor", "x", 6)


# --- drawer -----------------------------------------------------------------------------------------------------------


def cage(k):
    """Black box: open side to the left with its drilled rails, connector blocks at the back, slotted floor, fan box."""
    x0, x1, y0, y1 = lay.CAGE
    (t0, t1), (r0, r1), (f0, f1) = lay.TOP_Z, lay.RAIL_Z, lay.FANBOX
    b = "drawer"
    for a, c in ((y0, y0 + 14), (y1 - 14, y1)):  # corner posts
        k.bar(x0, x0 + 14, a, c, r1, t0, b)
        k.bar(x1 - 14, x1, a, c, r1, t0, b)
    k.bar(x0 + 14, x1, y0, y0 + 2.5, r1, t0, b)  # front plate
    k.bar(x0 + 120, x1, y1 - 2.5, y1, r1, t0, b)  # rear plate, open where cables leave
    k.bar(x0, x1 + 16, y0, y1, t0, t0 + 2, b)
    k.face_x("holes_top", x0 - 0.2, y0, y1, t0 - 18, t0)
    k.bar(x0, x0 + 2, y0, y1, t0 - 18, t0, b)
    for y in (y0, y1 - 2):
        k.bar(x0, x1 + 16, y, y + 2, t0 + 2, t1, b)
    k.bar(x0, x0 + 2, y0, y1, t0 + 2, t1, b)
    k.bar(x1 + 14, x1 + 16, y0, y1, t0 + 2, t1, b)
    k.bar(x0, x0 + 2, y0, y1, r0, r1, b)
    k.face_x("holes_low", x0 - 0.2, y0, y1, r0, r1)
    # inside: floor with its guides, roof, back wall of connector blocks
    z = r1
    k.quad([(x0 + 2, y0, z), (290, y0, z), (290, y1, z), (x0 + 2, y1, z)], "floor")
    k.bar(x0, x1, y0, y1, r0 + 2, r0 + 4, b)
    for x in (66, 150, 240):
        for n in range(1, 45):
            y = lay.slot(n)
            k.bar(x, x + 11, y - 5.4, y + 5.4, z, z + 1.9, "guidew", "z-")  # solid, so the card runs over it
    k.quad([(x0 + 2, y1, t0 - 0.2), (290, y1, t0 - 0.2), (290, y0, t0 - 0.2), (x0 + 2, y0, t0 - 0.2)], "floor")
    k.face_x("blocks", 290, lay.slot(1) - 9, lay.slot(44) + 9, lay.CARD_Z - 1, lay.CARD_Z + H + 1)
    k.bar(290.2, x1 - 4, y0 + 2, y1 - 2, r1, t0, "blocky")
    # fan box below
    k.bar(x0 + 6, x1 - 6, y0 + 16, y1 - 12, f0, f1, b)
    for y in (-220, -20, 235):
        k.screw_x(x0 + 6, y, f1 - 12, 4.4)
    for y in (y0 + 6, y1 - 6):
        for z in (430, 760):
            k.screw_x(x0, y, z, 3.4, col="hole")


def wire_side(k, rects):
    """Wrapped pins, power plugs in two rows on top, standoffs, the harness along the edge."""
    _, x1, y0, y1 = lay.CAGE
    k.bar(x1 - 3, x1, y0 + 4, y1 - 3, 388, 798, "pcbgreen")
    a, b = lay.slot(1) - 7, lay.slot(44) + 7
    k.face_x("wires", x1 + 12, a, b, 388, 776, True)
    for z, n in ((388, (0, 0, -1)), (776, (0, 0, 1))):
        p = [(x1, a, z), (x1 + 12, a, z), (x1 + 12, b, z), (x1, b, z)]
        k.quad(p if n[2] > 0 else p[::-1], "pinrow")
    for y, s in ((a, 1), (b, -1)):
        p = [(x1, y, 388), (x1 + 12, y, 388), (x1 + 12, y, 776), (x1, y, 776)]
        k.quad(p if s > 0 else [p[1], p[0], p[3], p[2]], "pincol")
    for y, z in lay.STANDOFFS:
        k.rod((x1, y, z), [(4, 0), (4, 21), (2, 21.2), (2, 17)], "nylon", "x", 6)
    top = lay.TOP_Z[1] - 12
    k.pipe(
        [
            (x1 + 20, y0 + 4, top - 26),
            (x1 + 22, y0 + 40, top),
            (x1 + 22, -40, top + 2),
            (x1 + 22, y1 - 40, top),
            (x1 + 6, y1 - 6, top - 10),
        ],
        4.2,
        "wiregrey",
        8,
    )
    for z, plugs in lay.PLUGS.items():
        for n, col in plugs:
            plug_leads(k, x1, lay.slot(n), z, top, col)


def plug_leads(k, x1, y, z, top, col):
    """Eight-pin plug of the backplane, its leads gathered into the harness."""
    k.bar(x1, x1 + 15, y - 17, y + 17, z - 5, z + 5, "nylon", "x-")
    for j in range(4):
        c = "wireyellow" if col == "wireblue" and j == 3 else col
        w = y - 10 + 6.6 * j
        d = 3 * j
        k.pipe(
            [
                (x1 + 15, w, z),
                (x1 + 27 + d * 0.5, w + 2, z - 20 - 2 * d),
                (x1 + 33 + d * 0.4, w - 12, z - 22 - d),
                (x1 + 28, y - 26, top - 22 + d),
                (x1 + 25, y - 32 - d, top),
            ],
            1.5,
            c,
            5,
        )
    k.bar(x1 + 24, x1 + 34, y - 25, y - 19, top - 32, top - 24, "nylon")
    k.rod((x1 + 22, y - 34, top), [(7, -2), (7, 2)], "nylon", "y", 8)


def fans(k):
    """Five fans in the box over the cage, seen once the hood is off."""
    x, z = 244.0, lay.TOP_Z[1] - 6
    x0, x1, y0, y1 = 186.0, lay.CAGE[1] + 14, *lay.CAGE[2:]
    k.bar(x0, x1, y0, y1, z - 3, z, "drawer")
    k.bar(lay.CAGE[0] + 2, x0, y0, y1, lay.TOP_Z[0] + 2, lay.TOP_Z[0] + 3, "drawer")
    for y in lay.FANS:
        k.quad(
            [
                (x - 57, y - 57, z + 0.2),
                (x + 57, y - 57, z + 0.2),
                (x + 57, y + 57, z + 0.2),
                (x - 57, y + 57, z + 0.2),
            ],
            "fan",
        )
        k.rod((x, y, z), [(56, 0), (56, 5), (52, 5.4), (52, 0.4)], "drawer", "z", 20)
        k.rod((x, y, z), [(20, 0), (20, 6), (17, 7.5)], "steel", "z", 14)


def slide(k, side, which):
    """One length of a drawer slide: 0 fixed in the rack, 1 the middle one, 2 on the drawer."""
    x = {-1: 35.0, 1: 486.0}[side]
    d, z0, z1 = -side, *lay.SLIDE
    in0, in1 = ((0, 2.0), (3.6, 5.6), (7.4, 9.4))[which]
    c = ((0, 0), (4, 4), (9, 9))[which]
    a, b = sorted((x + d * in0, x + d * in1))
    y0, y1 = ((-338, 304), (-336, 300), (-332, 290))[which]
    col = ("slidedark", "slidedark", "slide")[which]
    k.bar(a, b, y0, y1, z0 + c[0], z1 - c[1], col)
    if which < 2:  # rolled lips
        lo, hi = sorted((x + d * in0, x + d * (in1 + 1.3)))
        for z in (z0 + c[0], z1 - c[1] - 2):
            k.bar(lo, hi, y0, y1, z, z + 2, col)
    face = x + d * in0 if which else None
    if which == 2:
        s = side
        k.bar(*sorted((x + d * in1, 50 if side < 0 else 474)), y0 + 20, y0 + 40, z0 + 30, z1 - 30, "drawer")
        k.bar(*sorted((x + d * in1, 50 if side < 0 else 474)), y1 - 40, y1 - 20, z0 + 30, z1 - 30, "drawer")
        k.face_x("caution", face + s * 0.2, y0 + 28, y0 + 52, z0 + 16, z1 - 16, side > 0)
        for y in (y0 + 10, y0 + 110, y0 + 240):
            k.screw_x(face, y, (z0 + z1) / 2, 4.6, s)
    if which == 1:
        k.screw_x(face, y0 + 330, (z0 + z1) / 2, 6, side)


def bridge(k):
    """Cross pieces that carry the drawer from the right-hand slide: front and rear, over the supplies."""
    x = lay.CAGE[1] + 16
    for y0, y1 in ((lay.CAGE[2], lay.CAGE[2] + 3), (lay.CAGE[3] - 3, lay.CAGE[3])):
        k.bar(x, 474, y0, y1, 802, 858, "drawer")
    k.bar(474, 476, lay.CAGE[2], lay.CAGE[3], 814, 878, "drawer")


def rear_plate(k):
    """Rear of the drawer with the two printed tables of the supplies."""
    y = lay.CAGE[3]
    k.face_y("decal_upper", y + 0.3, 176, 300, 640, 774, True)
    k.face_y("decal_lower", y + 0.3, 176, 300, 452, 586, True)
    # band of flat cables down the rear, with its two clamps
    for i, (x0, x1) in enumerate(((68, 132), (78, 142))):
        d = y + 6 + 1.4 * i
        k.bar(x0, x1, d, d + 1, 372, 796, "ribbon")
        for j in range(1, 16):  # the wires show as fine ribs
            x = x0 + 4 * j
            k.bar(x - 0.5, x + 0.5, d + 1, d + 1.4, 372, 796, "wiregrey", "y-")
    for z in (752, 520):
        k.bar(56, 154, y, y + 5, z - 7, z + 7, "psublack")
        k.bar(56, 154, y + 9, y + 13, z - 7, z + 7, "alu" if z > 600 else "psublack")
        for x in (61, 149):
            k.rod((x, y + 13, z), [(3.4, 0), (3.4, 2), (2, 3)], "screw", "y", 8)


def label_cover(k):
    """Cover over the modules with the module utilization label, its latch at the front corner."""
    z = lay.TOP_Z[1] + 0.5
    k.bar(52, 184, -311, 279, z, z + 2, "drawer")
    a = lay.slot(1) - 11
    w, h = lay.LABEL
    k.quad([(68, a + w, z + 2.2), (68, a, z + 2.2), (68 + h, a, z + 2.2), (68 + h, a + w, z + 2.2)], "label")
    k.rod((60, -300, z + 2), [(6.5, 0), (6.5, 9), (5, 11)], "drawer", "z", 10)


def hood(k):
    """Slotted black guard over the fans: some sixty ribs, bent down at both sides, tied by lengthwise bars."""
    x0, x1, z0, z1 = 188.0, 302.0, lay.TOP_Z[1] + 1, 883.0
    y0, y1 = -308.0, 276.0
    n = 61
    p = (y1 - y0 - 4) / (n - 1)
    for i in range(n):
        y = y0 + p * i
        w = 4.6
        k.bar(x0 + 5, x1 - 5, y, y + w, z1 - 3, z1, "hood", "z-")
        k.bar(x0, x0 + 3, y, y + w, z0, z1 - 5, "hood", "z- z+")
        k.bar(x1 - 3, x1, y, y + w, z0, z1 - 5, "hood", "z- z+")
        for s, x in ((1, x0), (-1, x1)):  # the bend
            q = k._add([(x, y, z1 - 5), (x + s * 5, y, z1), (x + s * 5, y + w, z1), (x, y + w, z1 - 5)])
            k.poly([q, q + 1, q + 2, q + 3] if s > 0 else [q + 3, q + 2, q + 1, q], "hood")
    for x in (x0 + 5, 243.0, x1 - 8):
        k.bar(x, x + 3.5, y0, y1, z1 - 3.4, z1 - 0.4, "hood", "z-")
    for x in (x0 - 3, x1 - 1):
        k.bar(x, x + 4, y0, y1, z0, z0 + 3, "hood", "z-")
    for y in (y0, y1 - 3):
        k.bar(x0, x1, y, y + 3, z0, z1 - 4, "hood", "z-")
