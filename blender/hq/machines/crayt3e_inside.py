"""Insides of the T3E cabinets for the version that comes apart, in the cabinet's own frame. Places follow the maker's drawings (repair manual,
fig 2, 7, 9, 12 to 16, 31, 32 and 48; power manual, fig 2); depths are scaled from them by eye."""

import math

import geo
from machines import crayt3e_ends as ends
from machines import crayt3e_inlay as plan
from machines import crayt3e_layout as lay
from machines import crayt3e_module as mod
from machines.crayt3e_inkit import bend, fitted

X0, X1 = lay.INNER
MID = (X0 + X1) / 2
BOX = (X0 + 26, X1 - 26, 152, 420)  # power box: x0, x1, front, back
SUPPLY_Y = (900, 1165)
MODULE_Y = 1236
OUT_SLOT, OUT_SUPPLY = 23, 25
MAT_Y = (1262, 1690)
MAT_Z = ((78, 960), (1030, 1912))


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
        keep = k.wall(MID, y + 9.4, z + 150, 1)
        fitted(k, plan.INTER, 240, 300, False)
        k.m = keep
        k.block(MID - 120, MID + 120, y + 6, y + 9, z, z + 300, "pcbedge")
        k.wall_picture("inter", MID - 120, MID + 120, y + 9.4, z, z + 300, 1)


def bus_rails(k):
    """Copper rails under a clear cover on the side of the power box."""
    for n in range(6):
        y = 200 + 32 * n
        k.block(X0 + 4, X0 + 14, y, y + 20, 60, 1930, "copper")
    for z in (300, 800, 1300, 1800):
        k.block(X0 + 2, X0 + 16, 190, 396, z, z + 14, "phenol")


def supply_plate(k, side, z, full=False):
    """Cold plate under a module supply, with its handle and two hoses (repair manual, fig 2, 4 and 6)."""
    x0, x1 = supply_x(side)
    y0, y1 = SUPPLY_Y
    out = 1 if side == 0 else -1  # towards the middle
    inner = x1 if side == 0 else x0
    k.block(x0 + 4, x1 - 4, y0 - 6, y1, z - 21, z - 14, "plate")
    if full:
        k.block(x0 + 4, x1 - 40, y0 - 26, y0 - 6, z - 21, z - 14, "plate")
        k.block(x0 + 130, x0 + 146, y0 - 44, y0 - 26, z - 20, z - 15, "plate")
        k.block(x0 + 146, x0 + 190, y0 - 44, y0 - 34, z - 20, z - 15, "plate")
        for n, (u, v) in enumerate(HOLES):
            k.at(x0 + 24 + (x1 - x0 - 48) * u, y0 + 20 + (y1 - y0 - 40) * v, z - 21, ry=180)
            k.screw_head(0, 0, 0, 5, 2.4, "solder", 10)
        k.at()
    else:
        pts = [(x0 + 150, y0 - 4), (x0 + 150, y0 - 30), (x0 + 220, y0 - 30), (x0 + 220, y0 - 4)]
        k.wire([(x, y, z - 18) for x, y in pts], 4, "zinc", 4)
    if full:  # holes for the screws, on the side of the pad
        for u, v in HOLES:
            k.at(x0 + 24 + (x1 - x0 - 48) * u, y0 + 20 + (y1 - y0 - 40) * v, z - 14)
            k.tube([(4, 0), (4, 0.05)], "black", "z", 8)
        k.at()
    for n, col in enumerate(("red", "blue")):  # two hoses from the inner corner to the manifolds between the stacks
        q, y = inner - (24 + 24 * n) * out, PIPE_Y[n]
        path = [(q, y0 - 4, z - 16), (q, y + 14, z - 16), (q + 6 * out, y + 2, z - 16), (inner - 16 * out, y, z - 16)]
        k.wire(bend(path, 4) if full else path, 8, col, 10 if full else 5)
        k.at(inner, y, z - 16, rz=90 * out)
        if full:
            k.tube(
                [
                    (9, 26),
                    (11, 25),
                    (11, 20),
                    (12, 19),
                    (12, 12),
                    (10.6, 11),
                    (10.6, 9),
                    (12, 8),
                    (12, 1),
                    (6, 0.9, "black"),
                    (6, 1.2),
                ],
                "chrome",
                "y",
                14,
            )
            k.at(q, y0 - 6, z - 16)
            k.tube([(11, -9), (11, 0)], "chrome", "y", 6)
        else:
            k.tube([(11, 0), (11, 18)], "silver", "y", 6)
        k.at()


PIPE_Y = (SUPPLY_Y[0] - 26, SUPPLY_Y[0] - 54)  # manifolds of the supplies: red, blue
HOLES = (
    (0.03, 0.04),
    (0.97, 0.04),
    (0.03, 0.96),
    (0.97, 0.96),
    (0.35, 0.3),
    (0.65, 0.3),
    (0.5, 0.45),
    (0.35, 0.62),
    (0.65, 0.62),
    (0.2, 0.78),
    (0.8, 0.78),
)


def supply_x(side):
    return (BOX[0] + 4, MID - 8) if side == 0 else (MID + 8, BOX[1] - 4)


def supply_pad(k, side, z):
    """Pale thermal pad between the supply and its cold plate."""
    x0, x1 = supply_x(side)
    y0, y1 = SUPPLY_Y
    k.block(x0 + 8, x1 - 8, y0 + 4, y1 - 4, z - 14, z - 12.6, "pad")
    for u, v in HOLES:
        k.at(x0 + 24 + (x1 - x0 - 48) * u, y0 + 20 + (y1 - y0 - 40) * v, z)
        for a, b in ((-12.55, -12.5), (-14.05, -14.1)):
            k.tube([(4, min(a, b)), (4, max(a, b))], "dark", "z", 10)
    k.at()


def supply(k, side, z, full=False):
    """The box of a module power supply, its front with inlet, fuses, lamps and control socket towards the control end."""
    x0, x1 = supply_x(side)
    y0, y1 = SUPPLY_Y
    k.block(x0, x1, y0, y1, z - 12.6, z + 19, "zinc")
    pts = [
        (x0 + 3, y0 - 0.5, z - 12),
        (x1 - 3, y0 - 0.5, z - 12),
        (x1 - 3, y0 - 0.5, z + 18.4),
        (x0 + 3, y0 - 0.5, z + 18.4),
    ]
    if side:
        u0, v0, u1, v1 = k.rects["supply"][0]
        n = k._add(pts)
        k.poly([n, n + 1, n + 2, n + 3], [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])
    else:
        k.quad(pts, "supply")
    w = x1 - x0 - 6

    def at(mm):
        return x0 + 3 + w * mm / 320 if side == 0 else x1 - 3 - w * mm / 320

    if full:
        for mm in (66, 86):  # fuse holders
            k.at(at(mm), y0, z - 1.5, rx=90)
            k.tube([(7, 0), (7, 5), (6, 6)], "black", "z", 14)
            k.box(9, 1.6, 0.1, "grey", 0, 0, 6)
        k.at(at(30), y0, z + 3)  # frame of the inlet
        for a, b in ((-21, 0), (21, 0), (0, -12.5), (0, 12.5)):
            k.box(2.4 if a else 44, 4, 27 if a else 2.4, "black", a, -2, b - (13.5 if a else 1.2), floor=True)
        for a, b in ((-9, 0), (6, 6), (6, -6)):
            k.box(8, 5, 2, "pin", a, -2.5, b - 1, floor=True)
        k.at(at(292), y0, z + 3, rx=90)
        for a in (-13, 13):
            k.tube([(2.6, 0), (2.6, 5)], "solder", "z", 6)
            k.at(at(292) + a, y0, z + 3, rx=90)
        k.at()
        k.block(x0 + 70, x1 - 70, y1, y1 + 30, z - 3, z + 1, "copper")
        for n in range(4):
            k.at(x0 + 95 + (x1 - x0 - 190) * n / 3, y1 + 18, z + 1)
            k.tube([(5, 0), (5, 1.2)], "dark", "z", 10)
        k.at()
        for x in (x0 + 12, x1 - 12):
            for y in (y0 + 14, y1 - 14):
                k.screw_head(x, y, z + 19, 3, 1, "solder", 8)
        k.block(x0 + 26, x1 - 26, y0 + 34, y0 + 36, z + 19, z + 19.3, "grey")
    else:
        q = at(30)
        k.block(q - 17, q + 17, y0 - 26, y0 - 0.5, z - 7, z + 12, "black")  # plug of the cord
        q = at(292)
        k.block(q - 14, q + 14, y0 - 18, y0 - 0.5, z - 3, z + 9, "grey")


def supplies(k):
    for n in range(1, lay.SLOTS_N + 1):
        for side in (0, 1):
            if (n, side) != (OUT_SUPPLY, 0):
                supply(k, side, slot_z(n))
                if side == 0:
                    supply_plate(k, side, slot_z(n))


def cords(k):
    """Mains cords from the sockets of the breakers to the supplies, and the grey control cables from the interconnect boards."""
    for n in range(1, lay.SLOTS_N + 1):
        if n != OUT_SUPPLY:
            x0, x1 = supply_x(0)
            z, a = slot_z(n), x0 + 33
            sock = MID - 330 + 26
            sag = 12 + 7 * (n % 3)
            k.block(sock - 12, sock + 12, 440, 466, z - 10, z + 10, "black")
            k.wire(
                bend(
                    [
                        (sock, 464, z),
                        (sock, 520, z - 2),
                        ((sock + a) / 2, 690, z - sag),
                        (a, 820, z),
                        (a, SUPPLY_Y[0] - 24, z + 3),
                    ],
                    2,
                ),
                4.6,
                "lead",
                4,
            )
            b = x0 + 3 + (x1 - x0 - 6) * 292 / 320
            k.wire(
                bend(
                    [
                        (b, SUPPLY_Y[0] - 16, z + 3),
                        (b, 800, z - 6),
                        (MID - 100, 640, z - 16),
                        (MID - 92, 470, z - 4),
                        (MID - 92, 440, z - 4),
                    ],
                    2,
                ),
                3,
                "grey",
                4,
            )


def supply_hoses(k):
    """Upright manifolds of the supplies in the gap between their two stacks; a socket shows where the supply is taken out."""
    for y, col in zip(PIPE_Y, ("red", "blue"), strict=True):
        k.block(MID - 7, MID + 7, y - 12, y + 12, 44, 1936, col)
        k.at(MID - 7, y, slot_z(OUT_SUPPLY) - 16, rz=90)
        k.tube([(9, 0), (9, 0.5), (6, 0.5, "black"), (6, 0.6)], "steel", "y", 10)
        k.at()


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


def rail_blocks(k, x, z, s, row=(0, 1)):
    """Connectors in the rail of a slot: black blocks with cream inlays, facing s along x."""
    for r in row:
        for n in range(13):
            if n in (4, 9):
                continue
            y, h = MAT_Y[0] + 20 + 33 * n, z + (9.5 if r else -9.5)
            k.block(min(x, x + 9 * s), max(x, x + 9 * s), y - 14, y + 14, h - 5, h + 5, "black")
            q = x + 9.2 * s
            k.quad(
                [
                    (q, y - 12 * s, h - 3.6),
                    (q, y + 12 * s, h - 3.6),
                    (q, y + 12 * s, h + 3.6),
                    (q, y - 12 * s, h + 3.6),
                ],
                "holes",
            )


def wire_mat(k):
    """Ends of the module rails and the white ribbon cables that curl from rail to rail: the torus. The blocks at their ends are grey, green
    or blue after the three directions (cabling manual, table 3)."""
    a, b = MAT_Y
    x = X0 + 150
    k.block(x, x + 60, a - 20, b + 20, 44, 1938, "dark")
    for n in range(1, lay.SLOTS_N + 1):
        z = slot_z(n)
        k.block(x - 12, x, a - 14, b + 14, z - 15, z + 15, "zinc")
        for y in (a - 9, b + 9):
            k.at(x - 12, y, z, ry=-90)
            k.tube([(4, 0), (4, 2)], "steel", "z", 6)
        k.at()
        for q in range(13):
            if q == 6:
                continue
            y = a + 16 + 33 * q
            way = (q + n) % 3
            k.box(9, 27, 24, ("conn_x", "conn_y", "conn_z")[way], x - 16.5, y, z - 12)
            far = 1 + way
            z1 = z + lay.PITCH * far
            if n + far > lay.SLOTS_N:
                continue
            bow, lean = 26 + 19 * far + 5 * (q % 3), 5 * ((q * 7 + n * 3) % 5 - 2)
            path = []
            for t in range(6):
                p = math.pi * t / 5
                path.append(
                    (
                        x - 21 - bow * math.sin(p) ** 0.8,
                        y + lean * math.sin(p),
                        z + 7.5 + (z1 - z - 15) * (1 - math.cos(p)) / 2,
                    )
                )
            k.ribbon(path, (0, 1, 0))
        if n % 2:  # leads of the control system, in black sleeves with a plug
            k.wire(
                bend(
                    [
                        (x - 14, a + 207, z),
                        (x - 66, a + 212, z + 24),
                        (x - 74, a + 190, z + 80),
                        (x - 60, a + 214, z + 100),
                    ],
                    3,
                ),
                4,
                "lead",
                5,
            )
            k.box(20, 13, 26, "grey", x - 58, a + 214, z + 74, floor=True)


def module_block(k, i_out=OUT_SLOT):
    """Dark mass of the modules in their rails, with the slot of the one that comes out left free."""
    x0, x1 = lay.MOD_X[0] - 2, lay.MOD_X[1] + 2
    z = slot_z(i_out)
    y1 = lay.MOD_Y - 31
    lo, hi, back = z - 24.5, z + 24.5, MODULE_Y - 46
    k.block(x0, x1, back, y1, 44, lo, "dark")
    k.block(x0, x1, back, y1, hi, 1938, "dark")
    k.block(x0 - 30, x0, back, y1, lo, hi, "zinc")
    k.block(x1, x1 + 30, back, y1, lo, hi, "zinc")
    k.block(x0, x1, back, back + 5, lo, hi, "black")
    rail_blocks(k, x0 - 8.4, z, 1)
    rail_blocks(k, x1 + 8.4, z, -1)
    k.block(x1 + 32, X1 - 30, back, y1, 44, 1938, "dark")  # wire mat of the far side


def module_at():
    """Origin of the module that comes out, in the cabinet's frame."""
    return (sum(lay.MOD_X) / 2, lay.MOD_Y - 12 - mod.FRONT, slot_z(OUT_SLOT))


def hose_path(colour, n):
    """(place, turn) of the quick coupling of slot n on its manifold, and the way of its hose to the module: as on the closed model."""
    (ax, ay), (bx, by) = ends.RED
    q = math.hypot(bx - ax, by - ay)
    s = (0.2, 0.62)[n % 2]
    nx, ny = -(by - ay) / q, (bx - ax) / q
    px, py, z = ax + (bx - ax) * s, ay + (by - ay) * s, slot_z(n)
    mine = n == OUT_SLOT

    def at(d, dz=0.0):
        return (ends.flip(px + nx * d, colour), py + ny * d, z + 6 + dz)

    turn = -math.degrees(math.atan2(ends.flip(px + nx, colour) - ends.flip(px, colour), ny))
    end = ends.flip(lay.MOD_X[1] - 20, colour)
    tip = ends.flip(lay.MOD_X[1] + (38 if n % 2 else 16), colour)
    wide = n % 2
    pts = [
        at(56),
        at(84 if wide else 92, 7),
        (tip, 1964 if wide else 1956, z + 10),
        (end, lay.MOD_Y + 78, z - (0 if mine else 9)),
        (end, lay.MOD_Y - 4, z - (0 if mine else 10)),
    ]
    return at(0), turn, pts


def couplings(k, slots, part="both"):
    for n in slots:
        for colour in ("red", "blue"):
            at, turn, _ = hose_path(colour, n)
            k.at(*at, rz=turn)
            k.coupling(part, 14 if n == OUT_SLOT else 6)
    k.at()


def hoses(m, slots, sides=6, per=2):
    return [geo.tube("hose", hose_path(c, n)[2], 10, m[c + "hose"], sides, per) for n in slots for c in ("red", "blue")]
