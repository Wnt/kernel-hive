"""Insides of the T3E cabinets for the version that comes apart, in the cabinet's own frame. Places follow the maker's drawings (repair manual,
fig 2, 7, 9, 12 to 16, 31, 32 and 48; power manual, fig 2); depths are scaled from them by eye."""

import math

import bits
from machines import crayt3e_layout as lay
from machines import crayt3e_module as mod

X0, X1 = lay.INNER
MID = (X0 + X1) / 2
BOX = (X0 + 26, X1 - 26, 152, 420)  # power box: x0, x1, front, back
SUPPLY_Y = (900, 1195)
MODULE_Y = 1236
OUT_SLOT, OUT_SUPPLY = 23, 25
MAT_Y = (1262, 1690)
MAT_Z = ((78, 960), (1030, 1912))


class Kit(bits.Kit):
    def block(self, x0, x1, y0, y1, z0, z1, col, top=None):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, top, floor=True)

    def wall_picture(self, name, x0, x1, y, z0, z1, front=-1):
        """Printed face in an upright plane that looks along -y (or +y)."""
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        if front > 0:
            pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
        self.quad(pts, name)


def slot_z(n):
    return lay.FIRST + lay.PITCH * (n - 0.5)


def frame(k, right_wall=True):
    """Floor, roof, corner posts and the far wall."""
    f, r = lay.FRONT_BACK + 3, lay.REAR_BACK - 3
    k.block(X0, X1, f, r, 0, 38, "dark")
    k.block(X0, X1, f, r, 1945, 1957, "dark")
    for x in (X0, X1 - 26):
        for y in (f, r - 30, 452, MODULE_Y - 12):
            k.block(x, x + 26, y, y + 30, 38, 1945, "zinc")
    k.block(X1 - 8, X1 - 2, f + 30, r - 30, 38, 1945, "zinc")
    if not right_wall:
        k.block(X0 + 2, X0 + 8, f + 30, r - 30, 38, 1945, "zinc")


# ---------------------------------------------------------------- control end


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
    k.block(x0 + 6, x0 + 60, 250, 340, 470, 600, "white")  # alarm horn
    for z, w in ((640, 60), (560, 44)):
        k.block(x1 - 84, x1 - 84 + w, 280, 380, z, z + 66, "grey")  # filters of the control lines
    k.block(x1 - 170, x1 - 96, 280, 390, 610, 720, "grey")
    k.block(x0 + 40, x0 + 130, 190, 250, 44, 60, "copper")  # ground block
    for n in range(3):
        k.block(x0 + 48 + 28 * n, x0 + 68 + 28 * n, 200, 236, 60, 84, "silver")
    k.block(x1 - 150, x1 - 90, 200, 250, 44, 86, "black")


def filters(k):
    """The four filters of the mains."""
    for n in range(4):
        a = BOX[0] + 18 + 160 * n
        k.block(a, a + 148, 210, 400, 798, 1056, "silver")
        for q in (30, 74, 118):
            k.at(a + q, 206, 1030)
            k.tube([(6, 0), (6, 4)], "copper", "y", 8)
        k.at()
        k.block(a + 34, a + 114, 209, 210, 860, 960, "white")


def main_breaker(k):
    """CB1 with its lever and four leads."""
    x = MID - 20
    k.block(x - 115, x + 115, 220, 396, 190, 700, "dark")
    k.block(x - 100, x + 100, 196, 220, 330, 560, "black")
    k.block(x - 24, x + 24, 192, 196, 396, 500, "zinc")
    k.block(x - 11, x + 11, 158, 192, 452, 478, "white")
    for z in (250, 640):
        for n in range(4):
            k.at(x - 78 + 52 * n, 218, z)
            k.tube([(8, 0), (8, 3)], "solder", "y", 10)
    k.at()
    for n in range(4):
        q = x - 78 + 52 * n
        k.wire([(q, 330, 698), (q, 330, 742), (q, 340, 774)], 15, "black", 8)


def small_breakers(k):
    """CB2 to CB4 on their plate."""
    x0 = MID - 100
    k.block(x0, x0 + 200, 296, 300, 1160, 1370, "zinc")
    for n in range(3):
        a = x0 + 12 + 60 * n
        k.at()
        k.block(a, a + 54, 236, 296, 1206, 1318, "dark")
        k.block(a + 6, a + 48, 222, 236, 1254, 1270, "white")
        for q in range(3):
            for z in (1222, 1304):
                k.at(a + 10 + 17 * q, 233, z)
                k.tube([(4.5, 0), (4.5, 3)], "solder", "y", 8)
    k.at()


def control_supply(k, side):
    """One group of control supplies: a plate with ribbed supplies and their terminals."""
    a = BOX[0] + 18 if side == 0 else BOX[1] - 268
    k.block(a, a + 246, 386, 392, 1160, 1366, "zinc")
    for n in range(3):
        b = a + 8 + 78 * n
        k.block(b, b + 72, 246, 386, 1176, 1350, "silver")
        for q in range(6):
            k.block(b + 6 + 11 * q, b + 9 + 11 * q, 232, 246, 1186, 1296, "zinc")
        k.block(b + 4, b + 68, 238, 246, 1308, 1340, "black")
        for q in range(5):
            k.block(b + 9 + 12 * q, b + 16 + 12 * q, 235, 238, 1318, 1330, "solder")


def control_boards(k):
    """The two boards of the control system on the back wall, and the storage capacitors on the side walls."""
    x = BOX[0] + 24
    for name, z, w, h in (("ccs", 1402, 500, 250), ("mms", 1668, 500, 250)):
        k.block(x, x + w, 408, 411, z, z + h, "pcbedge")
        k.wall_picture(name, x, x + w, 407.7, z, z + h)
        for n in range(9):
            k.block(x + 24 + 52 * n, x + 62 + 52 * n, 394, 408, z + 8, z + 22, "white")
        for n in range(4):
            for q in range(3):
                k.block(x + 36 + 120 * n, x + 66 + 120 * n, 403, 408, z + 56 + 62 * q, z + 86 + 62 * q, "chip")


def capacitors(k):
    for x, s in ((BOX[1] - 8, -1), (BOX[0] + 8, 1)):
        k.block(min(x, x + 4 * s), max(x, x + 4 * s), 216, 330, 1620, 1900, "zinc")
        for z in (1700, 1812):
            k.at(x + s * 48, 212, z)
            k.tube([(38, 0), (38, 104)], "cap", "y", 18)
            for q in (-14, 14):
                k.at(x + s * 48 + q, 206, z)
                k.tube([(5, 0), (5, 6)], "solder", "y", 8)
        k.at()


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


# ---------------------------------------------------------------- behind the side door


def box_rear(k):
    """Back of the power box: two columns of small breakers, two rails of sockets for the cords, interconnect boards between them."""
    y = 420
    k.block(BOX[0], BOX[1], lay.BOX_Y, y, 40, 1944, "zinc")
    for s in (-1, 1):
        x = MID + s * 330
        k.block(x - 44, x + 44, y, y + 8, 60, 1930, "zinc")
        for n in range(1, lay.SLOTS_N + 1):
            z = slot_z(n)
            k.block(x - 38, x + 4, y + 8, y + 52, z - 20, z + 20, "black")
            k.block(x - 26, x - 8, y + 52, y + 60, z - 5, z + 5, "white")
            k.block(x + 12, x + 40, y + 8, y + 20, z - 14, z + 14, "dark")
    for n in range(5):
        z = 110 + 362 * n
        k.block(MID - 120, MID + 120, y + 6, y + 9, z, z + 300, "pcbedge")
        k.wall_picture("inter", MID - 120, MID + 120, y + 9.4, z, z + 300, 1)


def bus_rails(k):
    """Copper rails under a clear cover on the side of the power box."""
    for n in range(6):
        y = 200 + 32 * n
        k.block(X0 + 4, X0 + 14, y, y + 20, 60, 1930, "copper")
    for z in (300, 800, 1300, 1800):
        k.block(X0 + 2, X0 + 16, 190, 396, z, z + 14, "phenol")


def supply(k, side, z, full=False):
    """A module power supply: box on its cold plate, front towards the control end."""
    x0, x1 = (BOX[0] + 4, MID - 8) if side == 0 else (MID + 8, BOX[1] - 4)
    y0, y1 = SUPPLY_Y
    k.block(x0, x1, y0, y1, z - 15, z + 17, "zinc")
    k.block(x0 + 6, x1 - 6, y0 - 6, y1, z - 21, z - 15, "plate")
    out = 1 if side == 0 else -1  # towards the middle
    outer, inner = (x0, x1) if side == 0 else (x1, x0)

    def across(p, q, *rest):
        k.block(min(p, q), max(p, q), *rest)

    across(outer + 12 * out, outer + 58 * out, y0 - 14, y0, z - 8, z + 12, "black")  # plug of the cord
    for n in range(4):
        q = outer + (72 + 9 * n) * out
        across(q, q + 5 * out, y0 - 1.5, y0, z + 4, z + 9, "phenol")
    k.wire(
        [
            (x0 + 150, y0 - 4, z - 18),
            (x0 + 150, y0 - 30, z - 18),
            (x0 + 220, y0 - 30, z - 18),
            (x0 + 220, y0 - 4, z - 18),
        ],
        4,
        "zinc",
        4,
    )
    for n, col in enumerate(("red", "blue")):
        q, y = inner - (26 + 26 * n) * out, y0 - 24 - 24 * n
        k.wire(
            [(q, y0, z - 16), (q, y + 9, z - 16), (q + 7 * out, y, z - 16), (inner - 14 * out, y, z - 16)], 8, col, 6
        )
        k.at(min(inner - 16 * out, inner), y, z - 16)
        k.tube([(11, 0), (11, 16)], "silver", "x", 8)
        k.at()
    if full:
        k.block(x0 + 90, x1 - 90, y1, y1 + 12, z - 4, z, "copper")
        for n in range(9):
            k.at(x0 + 60 + (n % 3) * 120, y0 + 60 + (n // 3) * 95, z + 17)
            k.tube([(5, 0), (5, 1.5)], "dark", "z", 8)
        k.at()


def supplies(k):
    for n in range(1, lay.SLOTS_N + 1):
        for side in (0, 1):
            if (n, side) != (OUT_SUPPLY, 0):
                supply(k, side, slot_z(n))


def supply_hoses(k):
    """Upright manifolds of the supplies, between their two stacks."""
    for n, col in enumerate(("red", "blue")):
        y = SUPPLY_Y[0] - 24 - 24 * n
        k.block(MID - 7, MID + 7, y - 11, y + 11, 44, 1936, col)


# ---------------------------------------------------------------- module end


def side_wall(k):
    """Wall of the module bay with the two openings of the wire mat."""
    x0, x1 = X0 + 2, X0 + 8
    y0, y1 = MODULE_Y + 18, lay.REAR_BACK - 34
    a, b = MAT_Y
    k.block(x0, x1, y0, a, 38, 1945, "zinc")
    k.block(x0, x1, b, y1, 38, 1945, "zinc")
    for z0, z1 in ((38, MAT_Z[0][0]), (MAT_Z[0][1], MAT_Z[1][0]), (MAT_Z[1][1], 1945)):
        k.block(x0, x1, a, b, z0, z1, "zinc")
    for n in range(24):  # openings for the air
        z = 80 + 78 * n
        k.block(x0 - 0.8, x0, b + 60, b + 74, z, z + 46, "black")
        k.block(x0 - 0.8, x0, b + 100, b + 114, z + 20, z + 66, "black")


def mat_panel(k, i):
    """Frame-edged cover of one opening of the wire mat."""
    a, b = MAT_Y
    z0, z1 = MAT_Z[i]
    k.block(X0 - 1, X0 + 1.4, a - 14, b + 14, z0 - 14, z1 + 14, "zinc")
    for n in range(9):
        z = z0 - 4 + (z1 - z0 + 8) * n / 8
        for y in (a - 6, b + 6):
            k.at(X0 - 3.4, y, z)
            k.tube([(4, 0), (4, 2.6)], "solder", "x", 6)
    k.at()


def centre_plate(k):
    a, b = MAT_Y
    z0, z1 = MAT_Z[0][1] + 20, MAT_Z[1][0] - 20
    k.block(X0 - 1, X0 + 1.4, a - 14, b + 14, z0, z1, "zinc")
    for y in (a + 10, (a + b) / 2, b - 10):
        k.at(X0 - 3.4, y, (z0 + z1) / 2)
        k.tube([(4, 0), (4, 2.6)], "solder", "x", 6)
    k.at()


def wire_mat(k):
    """Ends of the module rails and the ribbon cables that bow from rail to rail: the torus."""
    a, b = MAT_Y
    x = X0 + 150
    k.block(x, x + 60, a - 20, b + 20, 44, 1938, "dark")
    for n in range(1, lay.SLOTS_N + 1):
        z = slot_z(n)
        k.block(x - 14, x, a - 12, b + 12, z - 7, z + 7, "zinc")
        for q in range(13):
            if q == 6:
                continue
            y = a + 16 + 33 * q
            far = 1 + (q + n) % 3
            z1 = z + lay.PITCH * far
            if n + far > lay.SLOTS_N:
                continue
            bow = 26 + 20 * far
            col = "white" if (q + 2 * n) % 7 else "grey"
            pts = (
                [(x - 12, z + 6)]
                + [(x - 12 - bow * math.sin(math.pi * t / 4), z + 6 + (z1 - z - 12) * t / 4) for t in (1, 2, 3)]
                + [(x - 12, z1 - 6)]
            )
            for (p, r), (p1, r1) in zip(pts, pts[1:]):
                quad = [(p, y - 12, r), (p, y + 12, r), (p1, y + 12, r1), (p1, y - 12, r1)]
                i = k._add(quad)
                k.poly([i + 3, i + 2, i + 1, i], col)
                k.poly([i, i + 1, i + 2, i + 3], col)
        if n % 4 == 1:  # leads of the control system
            k.wire(
                [
                    (x - 14, a + 210, z),
                    (x - 70, a + 214, z + 30),
                    (x - 74, a + 190, z + 120),
                    (x - 40, a + 196, z + 190),
                ],
                5,
                "black",
                5,
            )


def module_block(k, i_out=OUT_SLOT):
    """Dark mass of the modules in their rails, with the slot of the one that comes out left free."""
    x0, x1 = lay.MOD_X[0] - 2, lay.MOD_X[1] + 2
    z = slot_z(i_out)
    y1 = lay.MOD_Y - 31
    lo, hi = z - 24.5, z + 24.5
    k.block(x0, x1, MODULE_Y - 6, y1, 44, lo, "dark")
    k.block(x0, x1, MODULE_Y - 6, y1, hi, 1938, "dark")
    k.block(x0 - 30, x0, MODULE_Y - 6, y1, lo, hi, "zinc")
    k.block(x1, x1 + 30, MODULE_Y - 6, y1, lo, hi, "zinc")
    k.block(x0, x1, MODULE_Y - 8, MODULE_Y - 3, lo, hi, "black")
    k.block(x1 + 32, X1 - 30, MODULE_Y - 6, y1, 44, 1938, "dark")  # wire mat of the far side


def module_at():
    """Origin of the module that comes out, in the cabinet's frame."""
    return (sum(lay.MOD_X) / 2, lay.MOD_Y - 12 - mod.SIZE[1] / 2 - 20, slot_z(OUT_SLOT))
