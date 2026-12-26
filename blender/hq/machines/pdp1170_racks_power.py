"""PDP-11/70, opened: power supplies, power control, memory frame and the opened RL02. World frame, see
pdp1170_racks_layout.py."""

import math

from machines import pdp1170_racks_layout as lay
from machines import pdp1170_racks_boards as pb


def regulator(k, unit, name):
    """H744: black block, pin list and name on its front, nylon plug on top."""
    w, h, d = lay.REG
    y, z, x = lay.reg_y(unit, name), lay.PSU_Z[unit] + 14, lay.PSU_X[0]
    k.bar(x, x + d, y - w / 2, y + w / 2, z, z + h, "psublack")
    k.face_x("h744", x - 0.2, y - w / 2, y + w / 2, z, z + h)
    k.screw_x(x, y + 25, z + 66, 3)
    k.rod((x + 46, y - 17, z + h), [(3.2, 0), (3.2, 1.8), (2, 2.4)], "screw", "z", 8)
    k.bar(x + 12, x + 40, y + 6, y + 20, z + h, z + h + 22, "nylon", "z-")


def plug(k, unit, name, loose=False):
    """Plug of a regulator with its short bundle of leads to the row over the regulators."""
    h = lay.REG[1]
    y, z, x = lay.reg_y(unit, name), lay.PSU_Z[unit] + 14 + h + 22, lay.PSU_X[0]
    k.bar(x + 13, x + 39, y + 5, y + 21, z, z + 16, "nylonold")
    for i, c in enumerate(("wirered", "wireblack", "wirered", "wireblack", "wirered", "wirewhite")):
        a = (x + 16 + 4 * i, y + 13)
        k.pipe(
            [
                (*a, z + 16),
                (a[0], a[1] + 2, z + 30),
                (x + 44 + i, y - 4 + 2 * i, z + 42 - i),
                (x + 50 + 2 * i, y - 26, z + 38),
            ],
            1.6,
            c,
            5,
        )
    k.bar(x + 42, x + 53, y - 6, y - 1, z + 34, z + 46, "nylon")


def supply(k, unit):
    """H7420: shelf, back, fan housing over the regulators, the high transformer end at the front."""
    (x0, x1), (y0, y1), z0 = lay.PSU_X, lay.PSU_Y, lay.PSU_Z[unit]
    b, t, zt = "psublack", lay.TRAFO_Y, z0 + lay.PSU_H
    k.bar(x0 - 6, x1, y0, y1, z0, z0 + 2, b)
    k.bar(x0 - 6, x0 - 4, y0, y1, z0 - 8, z0 + 12, b)
    back = lay.PSU_BACK
    k.bar(x0 + 20, x1, y1 - 2, y1, z0 + 2, z0 + 214, b)
    k.bar(x0 + 64, x1, t, y1 - 2, z0 + 170, z0 + 214, b)  # fan housing, over the regulators and behind them
    k.bar(x1, back, t, y1, z0 + 2, z0 + 214, b)
    for y in (t + 8, y1 - 8):
        k.screw_x(back, y, z0 + 100, 3.2, 1)
    k.quad(
        [
            (x0 + 64, t, z0 + 214.2),
            (back, t, z0 + 214.2),
            (back, y1 - 2, z0 + 214.2),
            (x0 + 64, y1 - 2, z0 + 214.2),
        ],
        "vents",
    )
    for i in range(3):
        y = t + 62 + 106 * i
        k.face_x("fanport", x0 + 63.8, y - 26, y + 26, z0 + 178, z0 + 206)
    k.bar(x0, x1, y0, t, z0 + 2, zt, b)
    k.face_x("danger", x0 - 0.2, y0 + 2, t - 2, z0 + 4, zt - 2)
    for y, z in ((t - 9, zt - 48), (t - 9, zt - 58), (y0 + 10, z0 + 14)):
        k.screw_x(x0, y, z, 3.2)
    k.quad([(x0, y0, zt + 0.2), (x1, y0, zt + 0.2), (x1, t, zt + 0.2), (x0, t, zt + 0.2)], "trafotop")
    k.face_x("h7420_side", x1 + 0.2, y0 + 8, y0 + 130, zt - 80, zt - 30, True)
    k.face_y("breaker", y0 - 0.3, x0 + 10, x1 - 10, zt - 105, zt - 15)
    k.rod((x0 + 34, y0, zt - 78), [(9, 0), (9, -5), (6, -8)][::-1], "neon", "y", 12)
    # mains cord out of the back of the transformer end, down to an outlet of the 861; paper label at the rear end
    drop = 6 if unit == "upper" else -10
    cy, oy = lay.CONTROL[2], y0 + 34
    k.rod((x1, oy, zt - 74), [(11, 0), (11, 5), (8, 8)], "psublack", "x", 10)
    k.pipe(
        [
            (x1 + 2, oy, zt - 74),
            (x1 + 20, oy - 4, zt - 84),
            (x1 + 22, oy - 6 + drop, zt - 140),
            (x1 + 22, -110 + drop, 250),
            (x1 + 14, -40 + drop, 200),
            (x1 - 30 - 3 * drop, cy - 60, 160),
            (lay.CONTROL[0] + 368 + (-24 if drop > 0 else 0) * 2, cy - 26, 178 if drop > 0 else 136),
            (lay.CONTROL[0] + 368 + (-24 if drop > 0 else 0) * 2, cy - 1, 178 if drop > 0 else 136),
        ],
        6,
        "cordwhite",
        8,
    )
    k.bar(x0 + 74, back - 6, y1 - 32, y1 - 7, z0 + 214, z0 + 214.6, "cream", "z-")
    # plugs on the step, and the harness that runs along over the regulators
    for i, (x, z) in enumerate(((x0 + 14, zt - 16), (x0 + 14, zt - 40), (x0 + 50, zt - 30))):
        k.bar(x - 11, x + 11, t, t + 20, z - 8, z + 8, "nylonold", "y-")
        for j, c in enumerate(("wirered", "wirewhite", "wireblack")):
            u = x - 6 + 6 * j
            k.pipe(
                [
                    (u, t + 20, z),
                    (u + 2, t + 40, z - 2 + j),
                    (x0 + 52 + 3 * i, t + 70, z0 + 224 + 3 * j),
                    (x0 + 50 + 3 * i, t + 110, z0 + 226 + 3 * j),
                ],
                1.6,
                c,
                5,
            )
    for j, c in enumerate(("wirered", "wirewhite", "wireblack", "wirered", "wireblack", "wireblue")):
        a = math.tau * j / 6
        u, v = x0 + 53 + 3.4 * math.cos(a), z0 + 226 + 3.4 * math.sin(a)
        k.pipe([(u, t + 100, v), (u, 110, v + 3), (u, y1 - 16, v - 1)], 1.7, c, 5)
    for y in (t + 104, 100, 150, 210, 262):
        k.bar(x0 + 45, x0 + 61, y, y + 4, z0 + 218, z0 + 235, "nylon")


def meter(k):
    """Elapsed time meter: small square face on a screwed plate at the rear end of the upper supply."""
    x0, x1 = lay.PSU_X
    y, z = lay.PSU_Y[1], lay.PSU_Z["upper"]
    k.bar(x0 + 20, lay.PSU_BACK, y, y + 2.5, z + 6, z + 118, "psublack")
    a, b = (x0 + 20 + lay.PSU_BACK) / 2, z + 64
    k.bar(a - 17, a + 17, y + 2.5, y + 7, b - 17, b + 17, "psublack", "y-")
    k.face_y("meter", y + 7.2, a - 17, a + 17, b - 17, b + 17, True)
    for u, v in (
        (a, b + 25),
        (a - 24, b - 14),
        (a + 24, b - 14),
        (x0 + 28, z + 108),
        (x0 + 28, z + 16),
        (lay.PSU_BACK - 8, z + 108),
        (lay.PSU_BACK - 8, z + 16),
    ):
        k.rod((u, y + 2.5, v), [(3.2, 0), (3.2, 1.6), (2.2, 2.2)], "screw", "y", 8)


def control(k):
    """861-D: zinc box across the foot of the rack; breakers and lamps to the rear, outlets to the front."""
    x0, x1, y0, y1, z0, z1 = lay.CONTROL
    k.bar(x0, x1, y0, y1, z0, z1, "zn", "z+")
    k.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "zinctop")
    k.face_y("p861", y1 + 0.3, x0, x1, z0 + 2, z1 - 2, True)
    k.face_y("p861b", y0 - 0.3, x0, x1, z0 + 2, z1 - 2)
    for a, b in ((x0 - 2, x0 + 2), (x1 - 2, x1 + 2)):
        k.bar(a, b, y1 - 40, y1 + 3, z0, z1, "psublack")
    for y in (y0 + 40, y0 + 200):  # cable clamps on the lid
        k.bar(290, 316, y, y + 22, z1, z1 + 5, "nylonold", "z-")
    k.pipe(
        [
            (120, y0 - 2, z0 + 60),
            (120, y0 - 40, z0 + 56),
            (150, y0 - 80, z0 + 10),
            (260, y0 - 90, z0 + 6),
            (330, y0 - 60, z0 + 6),
        ],
        11,
        "cordgrey",
        10,
    )
    k.pipe([(303, y0 + 10, z1 + 8), (303, y0 + 120, z1 + 8), (303, y0 + 220, z1 + 8)], 4, "cordgrey", 8)


# --- memory frame -------------------------------------------------------------------------------------------------------


def mj_frame(k):
    """MJ11: open-topped box with the card guides in front, supply behind."""
    x0, x1, y0, y1, z0, z1 = lay.MJ
    b, split = "drawer", 100.0
    k.bar(x0, x1, y0, y1, z0, z0 + 2, b)
    for a, c in ((x0, x0 + 2), (x1 - 2, x1)):
        k.bar(a, c, y0, y1, z0 + 2, z1 - 3, b)
    k.bar(x0 + 2, x1 - 2, split, split + 3, z0 + 2, z1 - 62, b)
    mj_supply(k, split + 3)
    k.bar(x0 + 2, x1 - 2, y1 - 2, y1, z0 + 2, z1 - 3, b)
    k.face_y("mj_rear", y1 + 0.3, x0 + 4, x1 - 4, z0 + 4, z1 - 5, True)
    # front: frame with cross bars, two pale uprights
    for a, c in ((x0 + 2, x0 + 30), (x1 - 30, x1 - 2)):
        k.bar(a, c, y0, y0 + 3, z0 + 2, z1 - 3, b)
    for a, c in ((z0 + 2, z0 + 34), (z0 + 126, z0 + 136), (z1 - 40, z1 - 3)):
        k.bar(x0 + 30, x1 - 30, y0, y0 + 3, a, c, b)
    for x in (x0 + 118, x1 - 118):
        k.bar(x - 7, x + 7, y0 - 5, y0, z0 + 22, z1 - 24, "nylonold")
    z = z0 + 12
    k.quad([(x0 + 2, y0 + 3, z), (x1 - 2, y0 + 3, z), (x1 - 2, split, z), (x0 + 2, split, z)], "mj_floor")
    for y in (-316, -190, -60, 70):
        for n in range(1, 27):
            x = lay.MJ_SLOT1 + lay.PITCH * (n - 1)
            k.bar(x - 5, x + 5, y, y + 9, z, z + 14, "guidew", "z-")
    for s, x in ((-1, x0), (1, x1)):  # slides and tilting plate
        a, c = sorted((x, x + s * 5))
        k.bar(a, c, y0 + 10, y1 - 10, z0 + 60, z0 + 92, "alu")
        n = k._add(
            [
                (x + s * 5.4, -10 + 74 * math.cos(math.pi * i / 10), z0 + 92 + 74 * math.sin(math.pi * i / 10))
                for i in range(11)
            ]
        )
        k.poly([n + (i if s > 0 else 10 - i) for i in range(11)], "alu")
        for y in (y0 + 40, y0 + 120, y1 - 60):
            k.screw_x(x + s * 5, y, z0 + 76, 5, s)


def mj_supply(k, y):
    """Supply of the memory frame, open on top as in figure 4-29: two fans, transformer between four regulators."""
    x0, x1, _, y1, z0, z1 = lay.MJ
    mid, wall, (w, h, d) = (x0 + x1) / 2, y + 45, lay.REG
    for s in (-1, 1):
        x, z = mid + s * 106, z0 + 128
        k.rod(
            (x, y + 2, z), [(104, 0), (104, 32), (98, 34), (98, 6), (30, 6), (30, 28), (0.1, 30)], "psublack", "y", 28
        )
        k.quad(
            [
                (x - 50, wall - 0.4, z - 50),
                (x + 50, wall - 0.4, z - 50),
                (x + 50, wall - 0.4, z + 50),
                (x - 50, wall - 0.4, z + 50),
            ],
            "fan",
        )
        for i in range(2):
            u = mid + s * (x1 - mid - 38 - 68 * i)
            k.bar(u - w / 2, u + w / 2, y1 - 6 - d, y1 - 6, z1 - 30 - h, z1 - 30, "psublack")
            k.bar(u - 14, u + 14, y1 - 70, y1 - 56, z1 - 30, z1 - 10, "nylon", "z-")
        k.bar(mid + s * 38 - 24, mid + s * 38 + 24, wall + 26, y1 - 22, z0 + 60, z1 - 44, "nylonold")  # windings
    k.bar(x0 + 2, x1 - 2, wall, wall + 2, z0 + 2, z1 - 62, "drawer")
    k.bar(mid - 30, mid + 30, wall + 12, y1 - 10, z0 + 40, z1 - 28, "slide")  # core
    for i in range(5):  # its laminations
        u = mid - 24 + 12 * i
        k.bar(u - 1, u + 1, wall + 12, y1 - 10, z1 - 28, z1 - 27.4, "slidedark", "z-")


def mj_modules(k, rng):
    for n in range(1, 27):
        pb.mj_slot(k, n)
        pb.hexboard(k, rng, "high" if n in (13, 14) else "three", n % 2 == 1)
    pb.rest(k)


def mj_cover(k):
    x0, x1, y0, _, _, z1 = lay.MJ
    k.bar(x0, x1, y0, 97, z1 - 2.6, z1, "drawer")
    k.quad(
        [
            (x0 + 40, -190, z1 + 0.3),
            (x0 + 40 + 128, -190, z1 + 0.3),
            (x0 + 40 + 128, -40, z1 + 0.3),
            (x0 + 40, -40, z1 + 0.3),
        ],
        "mj_label",
    )


# --- RL02 ---------------------------------------------------------------------------------------------------------------


def ring_deck(k, rect, c, r, z, col, n=40):
    """Flat deck with a round hole."""
    x0, x1, y0, y1 = rect
    inner, outer = [], []
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        u, v = math.cos(a), math.sin(a)
        inner.append((c[0] + r * u, c[1] + r * v, z))
        t = min((x1 - c[0]) / u if u > 0 else (x0 - c[0]) / u, (y1 - c[1]) / v if v > 0 else (y0 - c[1]) / v)
        outer.append((c[0] + t * u, c[1] + t * v, z))
    a, b = k._add(inner), k._add(outer)
    corners = {}
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        t = math.atan2(y - c[1], x - c[0]) % math.tau
        corners[int(t * n / math.tau - 0.5) % n] = k._add([(x, y, z)])
    for i in range(n):
        j = (i + 1) % n
        mid = [corners[i]] if i in corners else []
        k.poly([a + i, b + i, *mid, b + j, a + j], col)


def rl_body(k, rear=True):
    """RL02 without its cartridge cover: casting with the round well, spindle, head opening, service cover behind."""
    x0, x1, y0, y1, z0, z1 = lay.RL
    cx, cy, r = lay.RL_WELL
    h, deck = lay.RL_HINGE, z1 - 26
    k.bar(x0, x1, y0, y1, z0, deck, "rlsheet", "z+")
    for a, c in ((x0, x0 + 6), (x1 - 6, x1)):
        k.bar(a, c, y0, h, deck, z1 - 20, "casting")
    ring_deck(k, (x0, x1, y0, h), (cx, cy), r, deck, "casting")
    floor = deck - 78
    n = 40
    a = k._add(
        [
            (cx + (r - 0.2) * math.cos(math.tau * i / n), cy + (r - 0.2) * math.sin(math.tau * i / n), deck)
            for i in range(n)
        ]
    )
    b = k._add(
        [
            (cx + (r - 7) * math.cos(math.tau * i / n), cy + (r - 7) * math.sin(math.tau * i / n), floor)
            for i in range(n)
        ]
    )
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + j, a + i, b + i, b + j], "casting")
    c = k._add(
        [
            (cx + (r - 7) * math.cos(math.tau * i / n), cy + (r - 7) * math.sin(math.tau * i / n), floor + 0.3)
            for i in range(n)
        ]
    )
    k.poly([c + i for i in range(n)], "well")
    k.rod(
        (cx, cy, floor),
        [(62, 0), (62, 18), (58, 22), (21, 22), (21, 33), (18, 35), (13, 35), (11, 42), (5, 53), (5, 58), (3, 60)],
        "spindle",
        "z",
        32,
    )
    for i in range(3):  # feet of the spindle bearing
        a = math.tau * i / 3 + 0.5
        k.rod((cx + 88 * math.cos(a), cy + 88 * math.sin(a), floor), [(10, 0), (10, 5), (6, 7)], "screw", "z", 10)
    k.rod((cx - 128, cy + 96, floor), [(4, 0), (4, 62), (3, 64)], "spindle", "z", 10)  # post
    # opening for the heads, at the rear of the well
    k.bar(cx - 40, cx + 40, h - 22, h - 2, floor + 6, deck - 14, "void", "y+")
    k.bar(cx - 34, cx + 34, h - 34, h - 22, floor + 26, floor + 32, "spindle")
    k.bar(cx - 34, cx + 34, h - 34, h - 22, floor + 40, floor + 46, "spindle")
    k.bar(x1 - 60, x1 - 30, h - 34, h - 12, deck, deck + 5, "psublack", "z-")  # latch
    k.bar(x0 - 2, x1 + 2, h + 1.5, y1, z1 - 20, z1, "rlsheet")
    if rear:
        k.face_y("rl_rear", y1 + 0.3, x0 + 4, x1 - 4, z0 + 4, z1 - 24, True)
    for s, x in ((-1, x0), (1, x1)):
        a, c = sorted((x, x + s * 5))
        k.bar(a, c, y0 + 6, y1 - 8, z0 + 100, z0 + 134, "steel")


def rl_lid(k):
    x0, x1, y0, _, _, z1 = lay.RL
    h = lay.RL_HINGE
    k.bar(x0 - 2, x1 + 2, y0 + 1, h, z1 - 3, z1, "rlsheet")
    for a, c in ((x0 - 2, x0 + 0.5), (x1 - 0.5, x1 + 2)):
        k.bar(a, c, y0 + 1, h, z1 - 19, z1 - 3, "rlsheet", "z+")
    k.bar(x0 + 0.5, x1 - 0.5, y0 + 1, y0 + 3.5, z1 - 19, z1 - 3, "rlsheet", "z+")
    k.bar(x1 - 74, x1 - 44, h - 44, h - 14, z1, z1 + 0.8, "psublack", "z-")  # release under its small cover


def drive_box(k, x0, z0, depth=602.0, h=254.0):
    """Body of a unit that stays shut."""
    y0 = lay.RL[2]
    k.bar(x0, x0 + 440, y0, y0 + depth, z0, z0 + h, "rlsheet")


def rl_rears(k):
    for x0, z0 in ((-480.5, 626.0), (40.5, 1026.0)):
        drive_box(k, x0, z0)
        k.face_y("rl_rear", lay.RL[3] + 0.3, x0 + 4, x0 + 436, z0 + 4, z0 + 234, True)
    drive_box(k, -480.5, 1160.0, 330.0)
