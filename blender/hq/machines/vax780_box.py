"""VAX-11/780, opened: the expansion cabinet as a Unibus options cabinet (H9602-D): the BA11-K box on its slides, cable
rollers, distribution panel and strain-relief bars. Frame and sources as in vax780_layout.py."""

import openable as op
from machines import vax780_layout as lay

X0, X1, Y0, Y1, Z0, Z1 = lay.BOX
SLOTS_X = X1 - 40.0  # slot 1 of the DD11-DK, at the right
RACK = (55.2, 537.8)  # 19-inch panels at the rear


def header_bar(k, a, b):
    """Zinc bar under the header, with its row of screws."""
    k.bar(a, b, 43.5, 45.5, 1409, 1426, "zinc")
    n = round((b - a - 40) / 115)
    for i in range(n + 1):
        k.tube_at(a + 20 + (b - a - 40) * i / n, 41.8, 1417.5, [(3.4, 0), (4, 1.7)], "steel", "y", 8)


def rails(k):
    """What stays in the cabinet."""
    # right 19-inch rail at the rear, opposite the front one
    a, b = lay.RAIL
    k.bar(a, b, 704, 706, 118, 1452, "zinc")
    k.bar(b - 2, b, 636, 704, 118, 1452, "zinc")
    header_bar(k, 74, 636)
    k.bar(26, 27.5, 118, 636, 300, 1441, "zincdark")  # wall at the left
    # outer members of the chassis slides
    for a, b in ((X0 - 17, X0 - 6), (X1 + 5, X1 + 8)):
        k.bar(a, b, 50, 690, 478, 522, "blackp")
    # cable rollers: a black tube with white bands
    for z in lay.ROLLERS:
        k.tube_at(
            74,
            78,
            z,
            [
                (19, 0, "sleeve"),
                (19, 125, "band"),
                (19, 178, "sleeve"),
                (19, 286, "band"),
                (19, 335, "sleeve"),
                (19, 446),
            ],
            "sleeve",
            "x",
            16,
        )
        for x in (70, 517):
            k.bar(x, x + 3, 48, 100, z - 24, z + 24, "zinc")
    # wire trough over the power controller
    for z in (310, 362):
        for y in (560, 660):
            k.wire([(74, y, z), (520, y, z)], 2.4, "brass", 5)
    for i in range(7):
        x = 84 + 70 * i
        k.wire([(x, 560, 362), (x, 560, 310), (x, 660, 310), (x, 660, 362)], 2.0, "brass", 4)
    # rear: distribution panel with sixteen line connectors and two more, strain-relief bars, connector plate
    y = 710
    a, b = RACK
    k.bar(a, b, y, y + 2, 727, 848, "zinc")
    for i in range(16):
        x = b - 42 - 25.4 * i
        k.bar(x - 7, x + 7, y + 2, y + 9, 764, 818, "steel", "y-")
        k.bar(x - 4.5, x + 4.5, y + 9, y + 9.6, 769, 813, "blackp", "y-")
    for z0 in (632, 1203):
        k.bar(a, b, y, y + 3, z0, z0 + 44, "zinc")
        k.bar(a + 60, b - 60, y + 3, y + 22, z0 + 38, z0 + 41, "zinc")
        for i in range(10):
            x = a + 80 + 36 * i
            k.bar(x, x + 18, y + 3, y + 5, z0 + 10, z0 + 30, "zincdark", "y-")
    k.bar(a, b, y, y + 2, 164, 302, "zinc")
    # flat cables from the distribution panel down to the box
    for i in range(2):
        x = 150 + 190 * i
        pts = [(700, 790), (672, 770), (664, 720), (668, 668), (690, 650)]
        n = k._add([(x + s, yy, zz) for yy, zz in pts for s in (0, 66)])
        for j in range(len(pts) - 1):
            q = n + 2 * j
            k.poly([q, q + 1, q + 3, q + 2], "ribbon")
            k.poly([q + 2, q + 3, q + 1, q], "ribbon")


def slot_x(n):
    return SLOTS_X - (n - 1) * lay.PITCH


def quad_card(k, x, y0, y1, z0, z1, handles=1, chips=True):
    """Board standing in the box, long side front to back, with its plastic handles on top."""
    k.bar(x - 0.8, x + 0.8, y0, y1, z0, z1, "card")
    n = max(1, handles)
    w = (y1 - y0) / n
    for i in range(n):
        c = y0 + w * (i + 0.5)
        k.bar(x - 3.4, x + 3.4, c - 21, c + 21, z1 - 1, z1 + 7, "plasticw", "z-")
    if chips:
        for i in range(max(1, int((y1 - y0) / 30))):
            for j in range(int((z1 - z0 - 30) / 27)):
                a, b = y0 + 9 + 30 * i, z0 + 22 + 27 * j
                k.bar(x + 0.8, x + 4.6, a, a + 19, b, b + 7, "chipb", "x-")


def box(k):
    """Chassis with its cards, regulators, fan and bezel."""
    t = 1.6
    for x, out in ((X0, -1), (X1 - t, 1)):  # sides with two rows of round holes
        k.bar(x, x + t, Y0, Y1, Z0, Z1 - 2, "zinc")
        xo = x + (t + 0.2 if out > 0 else -0.2)
        for i in range(6):
            for y, z in ((Y0 + 60 + 72 * i, Z1 - 32), (Y0 + 24 + 72 * i, Z1 - 66)):
                q = [
                    (xo, y + 13 * c, z + 13 * s)
                    for c, s in ((1, 0), (0.7, 0.7), (0, 1), (-0.7, 0.7), (-1, 0), (-0.7, -0.7), (0, -1), (0.7, -0.7))
                ]
                n = k._add(q)
                k.poly([n + j for j in (range(8) if out > 0 else reversed(range(8)))], "hole")
        k.bar(
            x - (4.4 if out < 0 else -t), x + (0 if out < 0 else t + 3), Y0 + 10, Y1 - 6, 484, 516, "steel"
        )  # inner slide
    k.bar(X0, X1, Y0, Y1, Z0, Z0 + t, "zinc")
    k.bar(X0 + t, X1 - t, Y0, Y0 + t, Z0, Z1 - 2, "zinc")
    k.bar(X0 + t, X1 - t, Y1 - t, Y1, Z0, Z0 + 70, "zinc")
    # black bezel, 19 inches wide, with its raised rim
    a, b = lay.BEZEL
    k.bar(a, b, Y0 - 11, Y0 - 1, Z0 - 2, Z1 + 2, "blackp")
    k.bar(a + 6, b - 6, Y0 - 14, Y0 - 11, Z0 + 4, Z1 / 2 + Z0 / 2 - 5, "smoke", "y+")
    k.bar(a + 6, b - 6, Y0 - 14, Y0 - 11, Z1 / 2 + Z0 / 2 + 5, Z1 - 4, "smoke", "y+")
    # card guides front and middle, white and magenta in turn
    mid = Y0 + 428
    for i in range(24):
        x = X1 - 40 - lay.PITCH * i
        col = "guidew" if i % 2 == 0 else "guidep"
        k.bar(x - 2.4, x + 2.4, Y0 + 4, Y0 + 9, Z0 + 70, Z1 - 24, col, "y- z-")
        k.bar(x - 2.4, x + 2.4, mid - 9, mid - 4, Z0 + 70, Z1 - 24, col, "y+ z-")
    k.bar(X0 + t, X1 - t, mid - 4, mid - 2, Z0 + 20, Z1 - 22, "zinc")
    k.bar(slot_x(9) - 10, slot_x(1) + 10, Y0 + 14, mid - 14, Z0 + 22, Z0 + 40, "blackp")
    # DD11-DK: terminator in 9, jumper in 1, grant cards between; the line interface of slot 2 is a part of its own
    w = (mid - 14 - Y0 - 14) / 6
    y = Y0 + 14
    quad_card(k, slot_x(9), y, y + 2 * w - 2, Z0 + 40, Z0 + 168, 2)
    quad_card(k, slot_x(1), y, y + 2 * w - 2, Z0 + 40, Z0 + 124, 2, False)
    for n in (9, 8, 7, 6, 5, 4, 3, 1):
        quad_card(k, slot_x(n), y + 3 * w, y + 4 * w - 2, Z0 + 40, Z0 + 84, 1, False)
    # rear third: power supply under a plate, regulators, fan
    k.bar(X0 + 6, X0 + 214, mid + 4, Y1 - 12, Z0 + 30, Z1 - 24, "zincdark")
    k.label("volts", 90, 44, X0 + 105, mid + 65, Z1 - 23.4)
    for i in range(2):
        x = X0 + 226 + 88 * i
        k.bar(x, x + 82, mid + 70, Y1 - 12, Z0 + 30, Z1 - 50, "zinc")
        for j in range(8):  # fins
            k.bar(x + 4 + 10 * j, x + 8 + 10 * j, mid + 74, Y1 - 16, Z1 - 50, Z1 - 30, "blackp", "z-")
    k.bar(X0 + 226, X1 - 14, mid + 6, mid + 52, Z0 + 40, Z1 - 40, "motor")
    k.tube_at(X0 + 312, mid + 5, Z0 + 125, [(58, 0), (58, 1)], "hole", "y", 20)


def lid(k):
    k.bar(X0 - 1, X1 + 1, Y0 + 2, Y0 + 446, Z1, Z1 + 1.6, "zinc")
    for x in (X0 - 2.2, X1 + 1):
        k.bar(x, x + 1.2, Y0 + 2, Y0 + 446, Z1 - 12, Z1 + 1.6, "zinc")
    for x in (X0 + 40, X1 - 40):
        for y in (Y0 + 30, Y0 + 420):
            k.tube_at(x, y, Z1 + 1.6, [(4, 0), (4, 1.4), (2.6, 2.4)], "steel", "z", 8)


def dz11(k):
    """M7819, the eight-line terminal interface: hex board with six handles. No photo of its face: a plain one."""
    w = Y0 + 14
    quad_card(k, slot_x(2), w, w + 398, Z0 + 40, Z0 + 246, 6)
    for i in range(2):
        k.bar(slot_x(2) + 0.8, slot_x(2) + 9, w + 40 + 200 * i, w + 96 + 200 * i, Z0 + 228, Z0 + 240, "blackp", "x-")


def parts(mk, exp):
    P, up = op.Part, op.move
    return [
        P("unibus_box", "UNIBUS box BA11-K", mk("ba11", exp, box), [up(7, (0, -600, 0), (0.3, 1))], ao=(1024, 1024), note="Holds the backplane, power regulators and fan for UNIBUS boards."),
        P("unibus_lid", "UNIBUS box cover", mk("ba11lid", exp, lid), [up(8, (0, 0, 240), (0, 0.6))], "unibus_box", note="Only the part over the boards."),
        P("card_lines", "Terminal line board M7819", mk("dz11", exp, dz11), [up(8, (0, 0, 190), (0.6, 1))], "unibus_box", note="Slot 2. A DZ11 connects eight terminals."),
    ]  # fmt: skip
