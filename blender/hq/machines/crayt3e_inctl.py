"""The power box at the control end of a T3E cabinet, in the cabinet's own frame: repair manual HMM-175 fig 7, 9, 12 to 16, 46 to 49, 53 and 54,
power manual HMM-176 fig 2. Depths are scaled from the drawings by eye."""

from machines import crayt3e_inlay as plan
from machines import crayt3e_layout as lay
from machines.crayt3e_inkit import bend, fitted
from machines.crayt3e_inside import BOX, MID


def power_box(k):
    x0, x1, y0, y1 = BOX
    k.block(x0, x1, y1 - 4, y1, 40, 1944, "zinc")
    k.block(x0, x0 + 4, y0, y1 - 4, 40, 1944, "zinc")
    k.block(x1 - 4, x1, y0, y1 - 4, 40, 1944, "zinc")
    for z in (40, 792, 1148, 1379, 1940):
        k.block(x0 + 4, x1 - 4, y0, y1 - 4, z, z + 4, "zinc")
    k.block(x0 + 4, x1 - 4, 330, 336, 1066, 1146, "zinc")  # plate for swapping the phases
    for n in range(3):
        k.block(x0 + 90 + 200 * n, x0 + 190 + 200 * n, 325, 330, 1092, 1112, "white")
    # conduit that brings the mains down on the right
    k.at(x1 - 62, 260, 796)
    k.tube([(24, 0), (24, 12), (17, 12), (17, 340), (24, 340), (24, 350)], "grey", "z", 14)
    k.at()
    k.block(x0 + 6, x0 + 60, 250, 340, 470, 600, "white")  # alarm horn, its slots to the front
    k.wall_picture("horn", x0 + 8, x0 + 118, 228, 478, 588)
    k.block(x0 + 4, x0 + 122, 229, 250, 474, 592, "white")
    k.wire(bend([(x0 + 34, 330, 470), (x0 + 40, 340, 420), (x0 + 20, 370, 340), (x0 + 16, 400, 200)], 3), 3, "red", 5)
    for z, w in ((640, 60), (560, 44)):
        k.block(x1 - 84, x1 - 84 + w, 280, 380, z, z + 66, "grey")  # filters of the control lines
        for q in (14, w - 14):
            k.block(x1 - 84 + q - 3, x1 - 84 + q + 3, 268, 280, z + 48, z + 54, "solder")
            k.wire(
                bend(
                    [
                        (x1 - 84 + q, 272, z + 51),
                        (x1 - 88 + q, 256, z + 66),
                        (x1 - 92 + q, 300, z + 110),
                        (x1 - 100, 380, z + 140),
                    ],
                    3,
                ),
                2.4,
                "lead",
                4,
            )
    k.block(x1 - 170, x1 - 96, 280, 390, 610, 720, "grey")
    k.block(x0 + 40, x0 + 130, 190, 250, 44, 60, "copper")  # ground block
    for n in range(3):
        k.block(x0 + 48 + 28 * n, x0 + 68 + 28 * n, 200, 236, 60, 84, "silver")
    k.block(x1 - 150, x1 - 90, 200, 250, 44, 86, "black")


def filters(k):
    """The four filters of the mains: cans with a bolt for every lead, cables from the plate that swaps the phases."""
    for n in range(4):
        a = BOX[0] + 18 + 160 * n
        k.block(a, a + 148, 210, 400, 798, 1056, "silver")
        for x in (a - 1, a + 143):  # folded seams
            k.block(x, x + 6, 207, 211, 798, 1056, "zinc")
        k.block(a + 14, a + 134, 200, 210, 1004, 1048, "black")
        for q in (36, 74, 112):
            k.at(a + q, 200, 1026, rx=90)
            k.tube([(9, 0), (9, 5), (5, 5), (5, 12), (4, 13)], "copper", "z", 6)
            k.at()
        for q in (50, 98):
            k.wire(
                bend([(a + q, 230, 1056), (a + q, 232, 1066), (a + q + 6, 270, 1082), (a + q + 8, 326, 1100)], 3),
                8,
                "lead",
                7,
            )
        k.wall_picture("strip", a + 30, a + 118, 206, 812, 822)
        k.block(a + 34, a + 114, 208.6, 210, 860, 960, "white")
        for x in (a + 10, a + 138):
            for z in (808, 1046):
                k.at(x, 207, z, rx=90)
                k.screw_head(0, 0, 0, 4, 2, "solder", 6)
        k.at()


def main_breaker(k):
    """CB1, four poles: covers over the terminals above and below, handle in the middle, thick leads at both ends."""
    x = MID - 20
    k.block(x - 115, x + 115, 236, 396, 190, 700, "dark")
    k.block(x - 115, x + 115, 206, 236, 318, 572, "dark")
    for z0, z1 in ((196, 312), (578, 694)):  # terminal covers
        k.block(x - 112, x + 112, 214, 236, z0, z1, "chip")
        for n in range(3):
            q = x - 52 + 52 * n
            k.block(q - 1.5, q + 1.5, 212, 214, z0, z1, "black")
        for n in range(4):
            for z in (z0 + 34, z1 - 34):
                k.at(x - 78 + 52 * n, 214, z, rx=90)
                k.screw_head(0, 0, 0, 7, 3, "solder", 10)
        k.at()
    k.block(x - 62, x + 62, 200, 206, 352, 538, "black")
    k.block(x - 26, x + 26, 197, 200, 384, 506, "zinc")
    k.block(x - 17, x + 17, 196.6, 197, 394, 496, "black")
    k.block(x - 12, x + 12, 158, 197, 454, 476, "white")
    k.block(x - 14, x + 14, 154, 164, 451, 479, "white")
    for a, c in ((-88, "red"), (88, "conn_y")):
        k.block(x + a - 9, x + a + 9, 203, 206, 520, 532, c)
    k.wall_picture("strip", x + 68, x + 106, 205.6, 400, 406)
    for n in range(4):
        q = x - 78 + 52 * n
        k.wire([(q, 330, 698), (q, 330, 742), (q, 340, 774)], 15, "lead", 12)
        k.wire(bend([(q, 330, 192), (q, 330, 150), (q + 8, 320, 100), (q + 14, 300, 58)], 2), 15, "lead", 12)


def small_breakers(k):
    """CB2 to CB4 on their plate."""
    x0 = MID - 100
    k.block(x0, x0 + 200, 296, 300, 1160, 1370, "zinc")
    for n in range(3):
        a = x0 + 12 + 60 * n
        k.at()
        k.block(a, a + 54, 252, 296, 1204, 1320, "dark")
        k.block(a, a + 54, 232, 252, 1234, 1290, "dark")
        k.block(a + 5, a + 49, 212, 232, 1256, 1267, "white")
        k.block(a + 12, a + 42, 230.6, 232, 1274, 1284, "white")
        for q in range(3):
            for z in (1219, 1305):
                k.at()
                k.block(a + 3 + 17 * q, a + 17 + 17 * q, 246, 252, z - 9, z + 9, "black")
                k.at(a + 10 + 17 * q, 246, z, rx=90)
                k.screw_head(0, 0, 0, 5, 1.6, "solder", 8)
            k.at()
            u = a + 10 + 17 * q
            k.wire(
                bend([(u, 256, 1316), (u, 258, 1338), (u + 3, 280, 1352), (u + 3, 294, 1366)], 3),
                2.6,
                ("lead", "red", "blue")[q],
                5,
            )
            k.wire(
                bend([(u, 256, 1208), (u, 256, 1186), (u - 3, 280, 1172), (u - 3, 294, 1164)], 3),
                2.6,
                ("lead", "red", "blue")[q],
                5,
            )
    k.at()


def control_supply(k, side):
    """One group of control supplies: a plate with three supplies in slotted cages, their terminal strips and leads."""
    a = BOX[0] + 18 if side == 0 else BOX[1] - 268
    k.block(a, a + 246, 386, 392, 1160, 1366, "zinc")
    for n in range(3):
        b = a + 8 + 78 * n
        k.block(b, b + 72, 246, 386, 1176, 1350, "silver")
        k.block(b + 3, b + 69, 240, 246, 1180, 1300, "zinc")
        for r in range(4):  # slots for the air
            for q in range(6):
                u, z = b + 9 + 10 * q, 1186 + 28 * r
                k.flat([(u, 239.7, z), (u + 5, 239.7, z), (u + 5, 239.7, z + 20), (u, 239.7, z + 20)], "black")
        for r in range(3):
            for q in range(8):
                u, y = b + 10 + 7.4 * q, 262 + 38 * r
                k.flat([(u, y, 1350.3), (u + 3, y, 1350.3), (u + 3, y + 28, 1350.3), (u, y + 28, 1350.3)], "black")
        k.block(b + 4, b + 68, 232, 246, 1306, 1340, "black")
        for q in range(6):
            k.block(b + 6 + 11 * q, b + 7.6 + 11 * q, 226, 232, 1306, 1340, "black")
        for q in range(5):
            u = b + 12.6 + 11 * q
            k.at(u, 232, 1326, rx=90)
            k.screw_head(0, 0, 0, 3.8, 1.8, "solder", 6)
            k.at()
            k.wire(
                bend([(u, 230, 1319), (u, 224, 1304), (u + 2, 226, 1240), (b + 36 + 3 * q, 234, 1170)], 3),
                1.7,
                ("lead", "red", "white", "yellow", "conn_y")[q],
                4,
            )
        k.block(b + 28, b + 52, 222, 234, 1200, 1206, "white")  # tie around the leads


def control_boards(k):
    """The two boards of the control system on the back wall with their flat cables."""
    x = BOX[0] + 24
    for name, z, w, h, parts in (("ccs", 1402, 500, 250, plan.CCS), ("mms", 1668, 500, 250, plan.MMS)):
        k.block(x, x + w, 405, 407, z, z + h, "pcbedge")
        k.wall_picture(name, x, x + w, 404.7, z, z + h)
        keep = k.wall(x + w / 2, 404.7, z + h / 2)
        fitted(k, parts, w, h)
        for u, v in (
            (0.02, 0.96),
            (0.5, 0.96),
            (0.98, 0.96),
            (0.02, 0.5),
            (0.98, 0.45),
            (0.02, 0.04),
            (0.5, 0.04),
            (0.98, 0.04),
            (0.7, 0.3),
        ):
            old = k.inset((u - 0.5) * w, (v - 0.5) * h, 0)
            k.tube([(4.6, 0), (4.6, 2), (3.4, 3)], "solder", "z", 8)
            k.m = old
        k.m = keep
    top, low = 1668, 1402
    for n, u in enumerate(
        (0.09, 0.215, 0.34, 0.465)
    ):  # flat cables from the upper board, tied in bundles towards the right wall
        a = x + 500 * u
        y = 386 - 5 * n
        k.block(a - 6, a + 6, 384, 397, top + 14, top + 96, "grey")
        k.ribbon(
            bend(
                [
                    (a, 385, top + 55),
                    (a + 12, y - 16, top + 40 - 2 * n),
                    (a + 60, y - 20, top - 4 - 3 * n),
                    (x + 520, y - 14, top - 2 - 3 * n),
                    (x + 560, 392 - 3 * n, top - 14 - 4 * n),
                ],
                4,
            ),
            (0, 0.25, 1),
            30,
        )
    for n, v in enumerate((0.72, 0.53, 0.33)):  # and from the lower one
        z = low + 250 * v
        k.block(x + 380, x + 470, 384, 397, z - 6, z + 6, "grey")
        k.ribbon(
            bend([(x + 425, 385, z), (x + 440, 366, z + 6), (x + 500, 368, z + 10), (x + 548, 388, z + 4 + 8 * n)], 4),
            (0.12, 0.2, 1),
            30,
        )


def capacitors(k):
    """Two storage capacitors on each side wall: clamps, a strip of clear plastic before them, leads."""
    for x, s in ((BOX[1] - 8, -1), (BOX[0] + 8, 1)):
        k.block(min(x, x + 4 * s), max(x, x + 4 * s), 246, 360, 1620, 1900, "zinc")
        for z in (1700, 1812):
            c = x + s * 48
            k.at(c, 242, z)
            k.tube([(34, 0, "black"), (36, 0.4, "black"), (38, 3), (38, 104)], "cap", "y", 24)
            k.tube([(39.4, 40), (40.6, 40), (40.6, 58), (39.4, 58)], "zinc", "y", 24)
            for q in (-14, 14):
                k.at(c + q, 242, z, rx=90)
                k.tube([(6, 0), (6, 5), (3.4, 5), (3.4, 10)], "solder", "z", 8)
                k.at()
                e = 26 if q > 0 else 0
                k.wire(
                    bend(
                        [
                            (c + q, 233, z),
                            (c + q + s * 14, 222, z - 12),
                            (c + s * 60, 250, z - 30 - e),
                            (c + s * 62, 350, z - 44 - e),
                            (c + s * 58, 400, z - 60 - e),
                        ],
                        3,
                    ),
                    2.8,
                    "red" if q > 0 else "lead",
                    5,
                )
            k.at()
            for d in (-1, 1):
                k.block(c - 3, c + 3, 284, 298, z + d * 41 - 6, z + d * 41 + 6, "zinc")


def panel_rear(k):
    """Back of the upper plate: cover over the display and switch boards, two dew point monitors with their cables."""
    y = 152.5
    a, b, c, d = lay.SWITCHES
    k.block(a - 6, b - 6, y, y + 52, c - 6, d + 6, "zinc")
    for x in (220, 356):
        k.block(x, x + 104, y, y + 78, 1500, 1760, "white")
        k.block(x + 26, x + 78, y + 78, y + 84, 1610, 1700, "dark")
        k.wire(
            [
                (x + 50, y + 40, 1500),
                (x + 44, y + 44, 1450),
                (x + 10, y + 40, 1412),
                (x - 20 if x < 300 else x - 60, y + 26, 1400),
                (170, y + 20, 1410),
            ],
            6,
            "black",
            6,
        )
