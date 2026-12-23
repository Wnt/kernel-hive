"""Supplies, heavy leads, flat cables and cords of the Alto II cabinet. Cabinet frame, see alto_layout.py for the places and
alto.sources.md, "Inside", for the sources."""

import math
import random

from inside import cable, smooth
from machines import alto_layout as lay
from machines.alto_inside import H, T, Z0, lug, sheet
from machines.ks10_racks_cards import bar, facing, rod
from machines.ks10_racks_ribbons import ribbon

# --- supplies -------------------------------------------------------------------------


def strip(k, x, y, n, along, z, step=9.5):
    """Barrier strip: black, a screw in every compartment."""
    ln = n * step + 3
    ax, ay = (ln, 16) if along == "x" else (16, ln)
    bar(k, x - ax / 2, x + ax / 2, y - ay / 2, y + ay / 2, z, z + 8, "black")
    for i in range(n + 1):
        q = -ln / 2 + 1.5 + i * step
        a, b = (x + q, y) if along == "x" else (x, y + q)
        w, d = (1.4, 16) if along == "x" else (16, 1.4)
        bar(k, a - w / 2, a + w / 2, b - d / 2, b + d / 2, z + 8, z + 14, "black", False)
        if i < n:
            a, b = (a + step / 2, b) if along == "x" else (a, b + step / 2)
            rod(k, 3.2, "z", z + 8, z + 10, a, b, "tin", 6)


def rayt(k, box):
    """One of the three light blue supplies."""
    (x0, x1), (y0, y1), (z0, z1) = box
    bar(k, x0, x1, y0, y1, z0, z1, "ray")
    facing(k, "b", x0, x1, z0, z1, y1 + 0.1, "ray_rear")
    facing(k, "l", y0, y1, z0, z1, x0 - 0.1, "ray_side")
    facing(k, "r", y0, y1, z0, z1, x1 + 0.1, "ray_side")
    ym = (y0 + y1) / 2
    strip(k, x0 + 78, ym + 8, 6, "x", z1)
    for x, y in ((x0 + 16, ym - 12), (x0 + 16, ym + 14)):  # output lugs on angle tabs
        bar(k, x - 7, x + 7, y - 1, y + 1, z1, z1 + 16, "tin")
        rod(k, 4.4, "y", y - 5, y - 1, x, z1 + 9, "tin", 6)
    r = random.Random(round(y0))
    for i, c in enumerate(("loomw", "black", "loomr", "loomo", "lugy", "wrap", "loomw", "loomr")):  # a loose bundle
        a = (x0 + 44 + 9.5 * (i % 6), ym + 8, z1 + 9) if i < 6 else (x0 + 16, ym - 12 + 26 * (i % 2), z1 + 10)
        p = lug(k, a, (a[0] - 5, ym - 11 + r.uniform(-3, 3), z1 + 14), "lugb", 2.4)
        way = [
            p,
            (x0 + 44 + r.uniform(-9, 9), y0 + 22 + r.uniform(-4, 5), z1 + r.uniform(9, 16)),
            (x0 + 27 + r.uniform(-3, 3), y0 + 18 + r.uniform(-3, 3), z1 + r.uniform(6, 13)),
            (x0 + 9, y0 + 22 + r.uniform(-9, 9), z1 + r.uniform(4, 13)),
            (x0 - 3.6, y0 + 24 + 3 * i, z1 - 3),
            (x0 - 3.6, y0 + 26 + 2 * i, z1 - r.uniform(28, 60)),
        ]
        cable(k.at(), way, 1.5, c, 5, 3)
    bar(k, x0 + 24, x0 + 28, y0 + 13, y0 + 25, z1 + 4, z1 + 15, "nylon")
    k.at()
    n = k._add(
        [
            (x0 + 34, y0 + 10, z1 + 15),
            (x0 + 58, y0 + 14, z1 + 17),
            (x0 + 54, y0 + 30, z1 + 15),
            (x0 + 32, y0 + 26, z1 + 17),
        ]
    )
    k.poly([n, n + 1, n + 2, n + 3], "tape")  # masking tape


def lhr(k):
    """The dark blue 5 V supply."""
    (x0, x1), (y0, y1), (z0, z1) = lay.PS4
    bar(k, x0, x1, y0, y1, z0, z1, "lhr")
    facing(k, "b", x0, x1, z0, z1, y1 + 0.1, "lhr_end")
    facing(k, "l", y0, y1, z0, z1, x0 - 0.1, "lhr_side")
    facing(k, "r", y0, y1, z0, z1, x1 + 0.1, "lhr_side")
    strip(k, x0 + 14, y0 + 62, 9, "y", z1, 10.5)
    for y in (y1 - 26, y1 - 58):
        bar(k, x0 + 14, x1 - 24, y - 11, y + 11, z1, z1 + 5, "ceramic")
        rod(k, 7, "z", z1 + 5, z1 + 8, x0 + 32, y, "tin", 6)
        rod(k, 3.6, "z", z1 + 8, z1 + 16, x0 + 32, y, "tin", 8)
    for z in (70, 290):  # spacers that held it to the side of the chassis
        for y in (y0 + 40, y1 - 40):
            rod(k, 5, "x", -H + T + 0.2, x0, y, z, "tin", 8)


LANES = [
    (-168 + 5.4 * (i % 3), lay.PS4[2][1] + 9 + 5.0 * (i // 3)) for i in range(6)
]  # x, z of the leads over the supply
BEND = (0, 362.2, lay.PS4[2][1] + 9)  # where they are bent up and out of the way


def loom_low(k):
    """Heavy orange and red leads, from the studs up the edge of the backplane to the top sheet's rear edge."""
    x = lay.BACK_X - 14
    for (y, z), (lx, lz), i in zip(lay.STUDS, LANES, range(6), strict=True):
        c = "loomr" if y > 300 else "loomo"
        p = lug(k, (x - 1, y, z), (x - 5, y + 20, z - 12), "lugy", 4.0)
        cable(
            k.at(),
            [
                p,
                (lx - 8, 331, z - 4),
                (lx - 12, 337, z + 30),
                (lx - 12, 338, max(z + 50, 270)),
                (lx - 4, 344, lz - 14),
                (lx, 351, lz - 3),
                (lx, BEND[1] + 0.6, lz),
            ],
            3.0,
            c,
            6,
            4,
        )
        if i % 2 == 0:
            q = lug(k, (x - 4, y, z), (x - 6, y + 10, z + 14), "lugb", 2.8)
            cable(k.at(), [q, (x - 12, 322, z + 24), (x - 12, 332, z + 6)], 1.3, "loomo", 5, 4)


def loom_high(k):
    """The rest of these leads, over the 5 V supply to its two studs."""
    x0, y1, zt = lay.PS4[0][0], lay.PS4[1][1], lay.PS4[2][1]
    for (y, _), (lx, lz), i in zip(lay.STUDS, LANES, range(6), strict=True):
        red = y > 300
        end = (x0 + 32, y1 - (26 if red else 58), zt + 12)
        way = (end[0] + 13, end[1] - 13 - 3 * (i % 3), zt + 13)
        cable(
            k.at(),
            [(lx, BEND[1] - 0.6, lz), (lx, 400, lz + 1), (lx + 2, 450, lz), (lx + 1, 490, lz), way],
            2.5,
            "loomr" if red else "loomo",
            6,
            4,
        )
        lug(k, end, way, "lugy", 4.0)
    a, b, lo, hi = LANES[0][0] - 2.7, LANES[2][0] + 2.7, LANES[0][1] - 2.7, LANES[5][1] + 2.7
    for y in (384, 436, 484):  # nylon ties
        for q in (
            (a, b, hi - 0.6, hi + 1),
            (a, b, lo - 1, lo + 0.6),
            (a - 1.4, a, lo, hi),
            (b, b + 1.4, lo, hi),
            (a - 1.4, a + 5, hi, hi + 4),
        ):
            bar(k, q[0], q[1], y - 2, y + 2, q[2], q[3], "nylon")


def covers(m):
    """Yellow sheets over the terminals, one a side."""
    (x0, x1), (y0, y1), (_, z1) = lay.PS4
    out = [sheet(m, "termcover", x0 - 6, x1 - 10, y1 - 76, y1 + 6, z1 + 24, z1 + 25.6)]
    left = list(out)
    a, b = lay.PS1[0][0] + 74, lay.PS1[0][1]
    right = [sheet(m, "termcover", a, b, 356, 598, 350, 351.6), sheet(m, "termcover", b - T, b, 356, 598, 332, 350)]
    return left, right


# --- flat cables and cords ----------------------------------------------------------------


def plug(k, x, y, z, w):
    """Grey edge connector on the tongues of a card, slotted ends."""
    bar(k, x + 2, x + 17, y - w / 2, y + w / 2, z - 7, z + 6, "grey")
    for s in (-1, 1):
        bar(k, x + 2.5, x + 16.5, *sorted((y + s * (w / 2 + 0.1), y + s * (w / 2 + 1.2))), z - 5, z + 4, "greydark")
    return x + 17


# Flat cables as they hang in the photo of the card side: (slot, tongue, width of plug, of cable, [(x, y, z), width direction])
TANGLE = (
    (9, 1, 72.0, 64.0, (((166, 152, 214), (0, 1, 0.1)), ((186, 140, 213), (0, 0.7, -0.7)), ((196, 124, 200), (0, 0.45, -0.9)), ((199, 109, 172), (0, 0.85, -0.5)),
                        ((192, 110, 130), (0, 1, 0)), ((180, 114, 84), (0, 1, 0)), ((188, 110, 40), (0, 1, 0)))),
    (9, 0, 72.0, 64.0, (((168, 232, 213), (0, 1, 0)), ((187, 224, 194), (0, 1, -0.2)), ((193, 197, 150), (0, 0.8, -0.6)), ((200, 160, 106), (0, 0.7, -0.7)), ((199, 126, 82), (0, 0.55, -0.83)),
                        ((182, 112, 66), (0, 0.6, -0.8)), ((166, 118, 48), (0, 0.9, -0.4)), ((168, 134, 28), (0, 1, 0)))),
    (13, 0, 40.0, 33.0, (((158, 151, 153), (0, 1, -0.1)), ((169, 136, 142), (0, 0.6, -0.8)), ((171, 114, 122), (0, 0.6, -0.8)), ((165, 102, 94), (0, 0.9, -0.4)), ((160, 112, 60), (0, 1, 0)), ((164, 126, 28), (0, 1, 0)))),
    (14, 0, 42.0, 33.0, (((158, 208, 136), (0, 1, -0.1)), ((172, 190, 120), (0, 0.7, -0.7)), ((176, 162, 96), (0, 0.8, -0.6)), ((166, 148, 66), (0, 1, -0.1)), ((172, 152, 28), (0, 1, 0)))),
    (21, 0, 60.0, 51.0, (((158, 184, 32), (0.3, 1, 0.1)), ((174, 168, 40), (0.8, 0.6, 0)), ((180, 156, 68), (0.6, -0.8, 0.2)), ((183, 164, 100), (0.6, -0.5, 0.6)), ((183, 190, 114), (0.6, 0, 0.8)), ((183, 220, 102), (0.6, 0.45, 0.65)),
                         ((183, 246, 66), (0.6, 0.7, 0.4)), ((183, 266, 40), (0.8, 0.4, 0.4)), ((184, 288, 29), (1, 0, 0.1)), ((184, 311, 27), (1, 0, 0)))),
)  # fmt: skip


def flats(k):
    """Flat cables at the lever edge of the cards: a loose tangle, folded forwards and down, the disk's in an arch."""
    y1, x = lay.CARD_Y, lay.CARD_X
    for n, t, w, r, way in TANGLE:
        y, z = y1 - sum(lay.CARDS[n][2][t]) / 2, lay.slot(n) - T / 2
        e = plug(k, x, y, z, w)
        ribbon(k, [(e, y, z), *(p for p, _ in way)], [(0, 1, 0), *(a for _, a in way)], r, 6)
    bar(k, x + 17.1, x + 17.6, y1 - 150, y1 - 116, lay.slot(13) - 5, lay.slot(13) + 4, "black")
    facing(k, "r", y1 - 150, y1 - 116, lay.slot(13) - 5, lay.slot(13) + 4, x + 17.7, "dsply")


def tail(k):
    """Grey flat cable that comes over the tray, folds over the edge of the connector plate and hangs down behind it."""
    ribbon(
        k,
        [
            (66, 500, 17),
            (44, 540, 22),
            (14, 574, 52),
            (-26, 596, 96),
            (-70, 608, 134),
            (-96, 618, 143),
            (-106, 627, 134),
            (-116, 629.5, 96),
            (-134, 628, 58),
            (-146, 629, 24),
        ],
        [
            (0.6, 0.8, 0),
            (0.6, 0.75, 0.1),
            (0.7, 0.5, -0.3),
            (0.8, 0.3, -0.4),
            (0.95, 0.1, -0.2),
            (1, 0, 0),
            (1, 0, 0),
            (1, 0, -0.2),
            (1, 0, -0.4),
            (1, 0, -0.2),
        ],
        51,
        6,
    )


def floor_flats(k):
    """The same cables along the foot of the chassis: a stack with its red edge outwards, strapped down."""
    for i in range(3):
        z = Z0 + T + 2 + 2.4 * i
        ribbon(
            k,
            [(170 - 2 * i, 60, z), (171 - 2 * i, 150, z + 1), (169 - 2 * i, 240, z), (166, 320, z)],
            [(-1, 0, 0)] * 4,
            62,
            3,
        )
    for y in (92, 296):
        bar(k, 134, 206, y - 5, y + 5, Z0 + T + 9, Z0 + T + 10.4, "nylon")


def disk_cable(k):
    """At the rear of the drive: plate with the clamp of the flat cable and the rectangular connector; the cable hangs down."""
    y, x, z = lay.DRIVE_Y[1] + 21, 58.0, 470.0
    bar(k, x - 62, x + 36, y, y + 2.4, z - 26, z + 26, "zincd")
    bar(k, x - 62, x - 32, y + 2.4, y + 6, z - 25, z + 25, "black")
    for dx in (-58, -36, 32):
        for dz in (-21, 21):
            rod(k, 2.8, "y", y + 2.4, y + 7, x + dx, z + dz, "tin", 8)
    bar(k, x - 20, x + 26, y - 14, y, z - 9, z + 9, "grey")
    facing(k, "f", x - 20, x + 26, z - 9, z + 9, y - 14.1, "block")
    ribbon(k, [(x - 40, y + 4, z), (x - 70, y + 6, z + 2), (x - 96, y + 11, z - 20), (x - 104, y + 11, z - 62), (x - 98, y + 8, z - 104)],
           [(0, 0, 1), (0, 0, 1), (-0.7, 0, 0.7), (-1, 0, 0.1), (-1, 0, 0)], 48, 6)  # fmt: skip


def disk_cord(k):
    """Black twisted power cord of the drive in its metal hood, coiled above the light blue supply."""
    y, x, z = lay.DRIVE_Y[1] + 21, 150.0, 474.0
    bar(k, x - 14, x + 14, y - 14, y + 16, z - 24, z + 24, "zincd")
    bar(k, x - 9, x + 9, y - 7, y + 9, z - 32, z - 24, "zincd")
    pts = [(x, y, z - 30), (x + 18, y + 10, z - 56)]
    pts += [
        (158 + 46 * math.cos(q), 635 - 1.35 * i, 366 + 50 * math.sin(q))
        for i, q in enumerate(math.radians(20 - 45 * i) for i in range(8))
    ]  # the coil
    pts += [
        (206, 624.6, 352),
        (196, 625, 290),
        (170, 626, 238),
        (128, 627, 208),
        (88, 627, 212),
        (62, 626, 252),
        (58, 626, 310),
        (66, 623, 352),
        (78, 608, 365),
        (92, 590, 364),
    ]
    path = smooth(pts, 4)
    for i in range(3):  # three twisted strands
        a = 2 * math.pi * i / 3
        k.at().wire(
            [
                (
                    p.x + 1.8 * math.cos(a + j * 0.9),
                    p.y + 1.5 * math.sin(a + j * 0.9),
                    p.z + 1.2 * math.sin(a + j * 0.9),
                )
                for j, p in enumerate(path)
            ],
            2.4,
            "black",
            5,
        )
